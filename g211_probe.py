"""G-211: a causal gate, replacement-material attempt, and true gate copier.

Explore only to first handoff (or quiescence); retain one native witness per
outcome instead of duplicating hundreds of paths in another audit archive.
"""
from collections import Counter
import hashlib
import json
from pathlib import Path

import genesis_kernel
from genesis_kernel import Universe
from g207_interface import make_template, match_interface
from g209_probe import KERNEL_HASH, closed, native_event

ROOT = Path(__file__).resolve().parent


def build(mode="gamma_gate"):
    assert mode in ("gamma_gate", "blocked_gate", "delta_gate")
    u = Universe(capacity=80, fuel=80)
    core, helper = u.new_agent("gamma"), u.new_agent("gamma")
    gate = u.new_agent("delta" if mode == "delta_gate" else "gamma")
    for a in (core, helper):
        u.connect((a, 1), (a, 2))
    packets = []
    for _ in range(2):
        d, t, b, r = [u.new_agent("delta") for _ in range(4)]
        u.connect((d, 2), (t, 0))
        u.connect((t, 1), (b, 0))
        u.connect((b, 1), (r, 0))
        packets.append([d, t, b, r])
    anchors = {}

    def cap(name, port):
        a = u.new_agent("gamma")
        u.connect((a, 0), (a, 2))
        u.connect((a, 1), port)
        anchors[name] = a

    d, t, b, r = packets[0]
    nd, nt, nb, nr = packets[1]
    u.connect((core, 0), (d, 0))
    u.connect((helper, 0), (d, 1))
    u.connect((gate, 1), (t, 2))
    u.connect((gate, 2), (nd, 0))
    u.connect((b, 2), (nd, 1))
    # The newborn replacement is routed to the NEXT gate's principal role.
    # Its other two connections must also be reconstructed to pass renewal.
    u.connect((r, 2), (nr, 1))
    cap("core_tail", (nt, 2))
    cap("helper_tail", (nb, 2))
    cap("gate_tail", (nr, 2))
    if mode == "blocked_gate":
        cap("blocked_gate", (gate, 0))
        cap("blocked_signal", (r, 1))
    else:
        u.connect((gate, 0), (r, 1))
    closed(u)
    codes = []
    for packet in packets:
        d, t, b, r = packet
        local = {a: i for i, a in enumerate(packet)}
        template = make_template(u, packet, {
            "core_in": (d, 0), "helper_in": (d, 1), "gate_signal": (r, 1),
            "core_out": (t, 2), "helper_out": (b, 2), "gate_out": (r, 2)})
        codes.append({"species": [u.agents[a] for a in packet],
                      "internal_wires": sorted(sorted([[local[a], p], [local[b], q]])
                                               for (a, p), (b, q) in template["internal_wires"]),
                      "slots": {name: [local[a], p] for name, (a, p) in template["slots"].items()}})
    assert codes[0] == codes[1]
    roles = {"core": core, "helper": helper, "gate": gate, "gate_species": u.agents[gate],
             "packets": packets, "anchors": anchors, "packet_codes": codes,
             "module_template": make_template(u, [core, helper, gate], {
                 "core": (core, 0), "helper": (helper, 0), "gate_signal": (gate, 0),
                 "gate_core": (gate, 1), "gate_next": (gate, 2)})}
    return u, roles


def handoff(u, roles, original):
    d, t, b, r = roles["packets"][1]
    outside = {"core": (d, 0), "helper": (d, 1), "gate_signal": (r, 1),
               "gate_core": (t, 2), "gate_next": (roles["anchors"]["core_tail"], 1)}
    context = {a for packet in roles["packets"] for a in packet} | set(roles["anchors"].values())
    mapping = match_interface(roles["module_template"], u, outside, context)
    peers = {name: u.wires.get(outside[name]) for name in ("core", "helper", "gate_signal")}

    def loop(peer):
        return (peer is not None and peer[1] == 0 and u.agents.get(peer[0]) == "gamma"
                and u.wires.get((peer[0], 1)) == (peer[0], 2))

    readiness = {name: loop(peer) for name, peer in peers.items()}
    newborn = {name: peer is not None and peer[0] not in original for name, peer in peers.items()}
    candidate = peers["gate_signal"]
    gate_wires = None
    if candidate is not None and u.agents.get(candidate[0]) in ("gamma", "delta"):
        gate_wires = {str(p): u.wires.get((candidate[0], p)) for p in (1, 2)}
    gate_ready = (candidate is not None and candidate[1] == 0
                  and u.agents.get(candidate[0]) == roles["gate_species"]
                  and u.wires.get((candidate[0], 1)) == outside["gate_core"]
                  and u.wires.get((candidate[0], 2)) == outside["gate_next"])
    proposed_ids = {peer[0] for peer in peers.values() if peer is not None}
    future = set(roles["packets"][1])
    residue = sorted(set(u.agents) - proposed_ids - future - set(roles["anchors"].values()))
    future_untouched = all(u.agents.get(a) == "delta" for a in future) and all(
        u.wires.get(a) == b for a, b in [((d, 2), (t, 0)), ((t, 1), (b, 0)), ((b, 1), (r, 0))])
    partition = (mapping is not None and future_untouched and
                 set(u.agents) == set(mapping.values()) | future | set(roles["anchors"].values()))
    native_map = mapping is not None and not (set(mapping.values()) & original)
    pair = next((p for p in u.active_pairs() if d in p), None)
    return {"next_input_enabled": pair is not None, "pair": list(pair) if pair else None,
            "role_ports": peers, "role_loops_ready": readiness, "role_newborn": newborn,
            "gate_candidate_auxiliary_wires": gate_wires,
            "required_gate_auxiliary_targets": {"1": outside["gate_core"], "2": outside["gate_next"]},
            "gate_topology_ready": gate_ready, "whole_module_map": mapping,
            "remaining_material_outside_proposed_roles": residue,
            "future_packet_untouched": future_untouched,
            "original_gate_consumed": roles["gate"] not in u.agents,
            "strict_native_gate_renewal": partition and native_map and gate_ready}


def classify(observed):
    if not observed["next_input_enabled"]:
        return "blocked"
    if not (observed["role_loops_ready"]["core"] and observed["role_loops_ready"]["helper"]):
        return "premature_release"
    if observed["strict_native_gate_renewal"]:
        return "renewed_gate"
    return ("ready_roles_wrong_gate_with_residue" if observed["remaining_material_outside_proposed_roles"]
            else "ready_roles_wrong_gate_clean")


def replay(initial, roles, trace):
    u = Universe.from_state(initial)
    original = set(u.agents)
    events = []
    checkpoints = [{"after": 0, "handoff": handoff(u, roles, original)}]
    for pair in trace:
        events.append(native_event(u, pair))
        checkpoints.append({"after": len(events), "handoff": handoff(u, roles, original)})
    final_observation = checkpoints[-1]["handoff"]
    return {"events": events, "checkpoints": checkpoints, "final": u.state(),
            "terminal": not u.active_pairs(), "outcome": classify(final_observation),
            "ledger": {"initial_agents": len(initial["agents"]),
                       "births": sum(len(e["born"]) for e in events),
                       "consumptions": sum(len(e["consumed"]) for e in events),
                       "final_agents": len(u.agents)}}


def scan(mode="gamma_gate"):
    start, roles = build(mode)
    initial, original = start.state(), set(start.agents)
    counts, lengths, examples = Counter(), Counter(), {}
    checks = Counter()
    prefixes = 0

    def visit(u, trace):
        nonlocal prefixes
        prefixes += 1
        assert prefixes <= 4096 and len(trace) <= 12, "Focused gate probe bound reached"
        observed = handoff(u, roles, original)
        pairs = u.active_pairs()
        if observed["next_input_enabled"] or not pairs:
            outcome = classify(observed)
            counts[outcome] += 1
            lengths[len(trace)] += 1
            for key in ("original_gate_consumed", "future_packet_untouched", "strict_native_gate_renewal"):
                checks[key] += bool(observed[key])
            checks["three_native_loops"] += all(observed["role_newborn"].values()) and all(observed["role_loops_ready"].values())
            if outcome not in examples:
                examples[outcome] = replay(initial, roles, trace)
            return
        for pair in pairs:
            child = Universe.from_state(u.state())
            native_event(child, pair)
            visit(child, trace + [list(pair)])

    visit(start, [])
    return {"mode": mode, "initial": initial, "roles": roles,
            "visited_prefixes": prefixes, "outcome_counts": dict(sorted(counts.items())),
            "path_lengths": dict(sorted(lengths.items())), "observation_counts": dict(checks),
            "representatives": examples}


def commutation_counterexample():
    u, roles = build("delta_gate")
    initial, original = u.state(), set(u.agents)
    trace = []
    # Prefer mixed interactions; this legal schedule deliberately exposes the
    # proposed material-preserving gate repair before its cleanup can finish.
    for _ in range(12):
        pairs = u.active_pairs()
        assert pairs, "Repair blocked before the expected counterexample"
        mixed = [p for p in pairs if {u.agents[a] for a in p} == {"gamma", "delta"}]
        pair = min(mixed or pairs)
        native_event(u, pair)
        trace.append(list(pair))
        observed = handoff(u, roles, original)
        if observed["next_input_enabled"]:
            assert classify(observed) == "premature_release"
            return {"initial": initial, "roles": roles, "path": replay(initial, roles, trace)}
    raise AssertionError("No counterexample within declared bound")


def run():
    from g211_copy_probe import run as copied_gate_run
    actual = hashlib.sha256(Path(genesis_kernel.__file__).read_bytes()).hexdigest()
    assert actual == KERNEL_HASH, "Founding kernel changed"
    candidate = scan()
    blocked = scan("blocked_gate")
    repair = commutation_counterexample()
    copied_gate = copied_gate_run()
    paths = list(candidate["representatives"].values()) + list(blocked["representatives"].values()) + [repair["path"]]
    count = sum(candidate["outcome_counts"].values())
    result = {
        "schema": "genesis-g211-renewing-gate-probe-v1", "kernel_sha256": actual,
        "hypothesis": "A native gate reconstructs its complete routing role and delays every entry of the next identical packet until core/helper restoration.",
        "contract": {
            "module": "Include core, helper, and every port of the gate in the labelled module template; require native replacement and a complete agent partition.",
            "identical_inputs": "Each architecture repeats one raw-delta packet constructor with exact species, indexed internal edges, and named cuts. The two architectures have different packet protocols.",
            "readiness": "Any principal interaction involving the next packet counts as input activity. The copied-gate candidate has multiple entry lanes; checking only its main D header would hide early R entry.",
            "scope": "The four-delta attempt is exhaustively checked to its first main-header release or quiescence. The six-delta candidate has two local gate-copy witnesses, one exact whole-module return, and one decisive early-entry counterexample; its full schedule space is not enumerated.",
        },
        "one_shot_gate_contract": {
            "inputs": "Two identical connected four-delta packets; exact internal edges and six named packet cuts are compared. No gamma gate/helper occurs in either packet.",
            "module": "Core and helper gamma loops plus one three-port gate; all five module cuts are matched with labels. A new gamma at the signal port alone is insufficient.",
            "replacement_placement": "First packet R.2 routes the newborn candidate to second packet R.1, the intended next gate principal boundary.",
            "boundary_limit": "Only one gate is installed. The second packet core continuation is passively terminated; it would need insertion of the regenerated gate at that boundary. Equal packet bodies do not establish an equal full module context; exact matching tests that missing reconstruction.",
            "outputs": "No separate product output. The R branch is reserved for proposed gate replacement, not silently counted as disposable output.",
            "runtime": "Only Universe.rewrite changes live graphs; the blocked-gate caps and gate species change are separate initial constructions.",
            "scope": "All enabled-pair choices through first release or quiescence for gamma-gate and blocked-gate cases. One early-release prefix rejects the delta-gate repair. Later packet processing is not explored.",
            "bounds": "At most 4096 prefixes and 12 events per exhaustive case, 12 events for the counterexample; capacity/fuel 80. One representative per outcome is retained.",
        },
        "one_shot_gate_attempt": candidate, "gate_blocked": blocked, "commutating_repair": repair,
        "copied_gate_candidate": copied_gate,
        "summary": {
            "one_shot_gate_release_paths_checked": count,
            "one_shot_gate_ready_role_paths": count - candidate["outcome_counts"].get("premature_release", 0) - candidate["outcome_counts"].get("blocked", 0),
            "loop_replacement_renewal_paths": candidate["outcome_counts"].get("renewed_gate", 0),
            "blocked_control_paths": sum(blocked["outcome_counts"].values()),
            "blocked_control_release_paths": sum(v for k, v in blocked["outcome_counts"].items() if k != "blocked"),
            "repair_counterexample_events": len(repair["path"]["events"]),
            "exact_native_gate_copy_witnesses": copied_gate["summary"]["exact_gate_copy_witnesses"],
            "whole_native_module_return_events": copied_gate["summary"]["whole_native_module_return_events"],
            "whole_native_module_return_demonstrated": copied_gate["summary"]["whole_native_module_return"],
            "premature_future_entry_counterexample_events": copied_gate["summary"]["earliest_retained_premature_entry_events"],
            "retained_event_records": sum(len(p["events"]) for p in paths) + copied_gate["summary"]["retained_event_records"],
            "protected_native_gate_renewal_demonstrated": copied_gate["summary"]["protected_all_entry_handoff"],
        },
    }
    (ROOT / "g211_probe.json").write_bytes((json.dumps(result, sort_keys=True, indent=2) + "\n").encode("utf-8"))
    return result


if __name__ == "__main__":
    print(json.dumps(run()["summary"], indent=2))
