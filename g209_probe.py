"""G-209: identical packets, native readiness, and whole-protector renewal.

Small fixed constructions only. The inherited kernel performs every transition;
the inherited slot matcher distinguishes core restoration from full support.
"""
import hashlib
import json
from pathlib import Path

import genesis_kernel
from genesis_kernel import ARITY, Universe
from g207_interface import make_template, match_interface

ROOT = Path(__file__).resolve().parent
KERNEL_HASH = "67ae1afcbac32ca8d6422c95c331dfda5bba367cda8d6d4cfd2b85b9cec1ace2"


def closed(u):
    u.validate()
    assert len(u.wires) == sum(ARITY[s] + 1 for s in u.agents.values())


def packet_code(u, packet, entry, continuation, output=None):
    """Exact indexed packet graph with named cuts, modulo its local agent IDs."""
    local = {a: i for i, a in enumerate(packet)}
    names = {"entry": entry, "continuation": continuation}
    if output is not None:
        names["output"] = output
    template = make_template(u, packet, names)
    return {
        "species": [u.agents[a] for a in packet],
        "internal_wires": sorted(sorted([[local[a], p], [local[b], q]])
                                 for (a, p), (b, q) in template["internal_wires"]),
        "slots": {k: [local[a], p] for k, (a, p) in template["slots"].items()},
    }


def build(design, n=3):
    assert design in ("gamma_dimer", "delta_dimer", "blocked_dimer", "bare_delta", "epsilon_control")
    assert 1 <= n <= 3
    dimer = design.endswith("dimer")
    u = Universe(capacity=64, fuel=64)
    core = u.new_agent("epsilon" if design == "epsilon_control" else "gamma")
    if u.agents[core] == "gamma":
        u.connect((core, 1), (core, 2))
    packets, inputs, helpers = [], [], []
    for _ in range(n):
        d = u.new_agent("delta")
        inputs.append(d)
        packet = [d]
        if dimer:
            h = u.new_agent("delta" if design == "delta_dimer" else "gamma")
            helpers.append(h)
            packet.append(h)
            u.connect((d, 1), (h, 2))
            u.connect((d, 2), (h, 0))
        packets.append(packet)
    anchors = {}

    def cap(name, peer):
        a = u.new_agent("gamma")
        u.connect((a, 0), (a, 2))
        u.connect((a, 1), peer)
        anchors[name] = a

    for i, d in enumerate(inputs):
        exit_port = (helpers[i], 1) if dimer else (d, 2)
        if i + 1 < n:
            u.connect(exit_port, (inputs[i + 1], 0))
        else:
            cap("tail", exit_port)
        if not dimer:
            cap(f"output_{i}", (d, 1))
    if design == "blocked_dimer":
        cap("blocked_core", (core, 0))
        cap("blocked_input", (inputs[0], 0))
    else:
        u.connect((core, 0), (inputs[0], 0))
    closed(u)
    codes = [packet_code(u, p, (inputs[i], 0),
                         (helpers[i], 1) if dimer else (inputs[i], 2),
                         None if dimer else (inputs[i], 1)) for i, p in enumerate(packets)]
    assert all(c == codes[0] for c in codes)
    roles = {"core": core, "inputs": inputs, "helpers": helpers,
             "packets": packets, "anchors": anchors,
             "core_template": make_template(u, [core], {"input": (core, 0)}),
             "packet_codes": codes, "whole_template": None,
             "initial_whole_module": [core], "reserved_helpers": helpers[1:]}
    if dimer:
        # Alternative accounting of this SAME graph: H1 belongs to the whole
        # protector; H2/H3 are its preinstalled replacements, not new material.
        h = helpers[0]
        roles["initial_whole_module"] = [core, h]
        roles["whole_template"] = make_template(u, [core, h], {
            "input": (core, 0), "return_a": (h, 2),
            "return_b": (h, 0), "next": (h, 1)})
    return u, roles


def observations(u, roles):
    found = []
    packet_ids = {a for p in roles["packets"] for a in p}
    context = set(roles["inputs"]) | set(roles["anchors"].values())
    for i, d in enumerate(roles["inputs"]):
        pair = next((p for p in u.active_pairs() if d in p), None)
        if pair is None:
            continue
        core_map = match_interface(roles["core_template"], u, {"input": (d, 0)},
                                   packet_ids | set(roles["anchors"].values()))
        row = {"packet": i + 1, "pair": list(pair), "core_ready": core_map is not None,
               "core_map": core_map,
               "earlier_inputs_consumed": not (set(roles["inputs"][:i]) & set(u.agents))}
        if roles["whole_template"] is not None:
            following = ((roles["inputs"][i + 1], 0) if i + 1 < len(roles["inputs"])
                         else (roles["anchors"]["tail"], 1))
            outside = {"input": (d, 0), "return_a": (d, 1), "return_b": (d, 2), "next": following}
            structural = match_interface(roles["whole_template"], u, outside, context)
            strict = match_interface(roles["whole_template"], u, outside,
                                     context | set(roles["reserved_helpers"]))
            eligible = sorted(set(u.agents) - context - set(roles["reserved_helpers"]))
            row.update({"whole_shape_map": structural, "whole_without_reserve_map": strict,
                        "reserved_helpers_in_shape": sorted(set((structural or {}).values()) & set(roles["reserved_helpers"])),
                        "eligible_whole_module_agents": eligible,
                        "whole_module_agent_deficit_without_reserve": max(0, 2 - len(eligible))})
        found.append(row)
    return found


def native_event(u, pair):
    before = set(u.agents)
    assert tuple(pair) in u.active_pairs()
    rule = u.rewrite(*pair)
    closed(u)
    return {"pair": list(pair), "rule": rule,
            "born": sorted(set(u.agents) - before),
            "consumed": sorted(before - set(u.agents))}


def replay(initial, roles, trace):
    u = Universe.from_state(initial)
    checkpoints = [{"after": 0, "enabled": observations(u, roles)}]
    events = []
    for pair in trace:
        events.append(native_event(u, pair))
        checkpoints.append({"after": len(events), "enabled": observations(u, roles)})
    all_observations = [r for c in checkpoints for r in c["enabled"]]
    later = [r for r in all_observations if r["packet"] > 1]
    later_packets = sorted({r["packet"] for r in later})
    context = set(roles["inputs"]) | set(roles["anchors"].values())
    eligible = sorted(set(u.agents) - context - set(roles["reserved_helpers"]))
    final_core = match_interface(roles["core_template"], u,
                                {"input": (roles["anchors"]["tail"], 1)},
                                {a for p in roles["packets"] for a in p} | set(roles["anchors"].values()))
    return {"events": events, "checkpoints": checkpoints, "final": u.state(),
            "terminal": not u.active_pairs(), "terminal_core_map": final_core,
            "all_inputs_consumed": not (set(roles["inputs"]) & set(u.agents)),
            "all_enabled_inputs_core_ready": bool(all_observations) and all(r["core_ready"] for r in all_observations),
            "inputs_consumed_in_order": all(r["earlier_inputs_consumed"] for r in all_observations),
            "later_packets_observed": later_packets,
            "all_later_whole_modules_without_reserve": bool(later) and roles["whole_template"] is not None
                and later_packets == list(range(2, len(roles["inputs"]) + 1))
                and all(r["whole_without_reserve_map"] is not None for r in later),
            "ledger": {"initial_agents": len(initial["agents"]),
                       "births": sum(len(e["born"]) for e in events),
                       "consumptions": sum(len(e["consumed"]) for e in events),
                       "final_agents": len(u.agents),
                       "original_helpers_consumed": sorted(set(roles["helpers"]) - set(u.agents)),
                       "eligible_final_whole_module_agents": eligible}}


def explore(design, n=3):
    start, roles = build(design, n)
    initial = start.state()
    paths, prefixes = [], 0

    def visit(u, trace):
        nonlocal prefixes
        prefixes += 1
        assert prefixes <= 128 and len(trace) <= 12, "Focused probe bound reached"
        pairs = u.active_pairs()
        if not pairs:
            paths.append(replay(initial, roles, trace))
            return
        for pair in pairs:
            child = Universe.from_state(u.state())
            native_event(child, pair)
            visit(child, trace + [list(pair)])

    visit(start, [])
    return {"design": design, "initial": initial, "roles": roles,
            "visited_prefixes": prefixes, "paths": paths}


def first_counterexample(design):
    u, roles = build(design)
    initial, trace = u.state(), []
    for _ in range(12):
        pairs = u.active_pairs()
        assert pairs, "Candidate blocked before expected readiness violation"
        pair = pairs[0]
        native_event(u, pair)
        trace.append(list(pair))
        bad = [r for r in observations(u, roles) if r["packet"] > 1 and not r["core_ready"]]
        if bad:
            return {"design": design, "initial": initial, "roles": roles,
                    "counterexample": replay(initial, roles, trace), "violations": bad}
    raise AssertionError("No counterexample within declared bound")


def run():
    actual = hashlib.sha256(Path(genesis_kernel.__file__).read_bytes()).hexdigest()
    assert actual == KERNEL_HASH, "Founding kernel changed"
    candidate = explore("gamma_dimer")
    controls = [explore("blocked_dimer"), explore("epsilon_control")]
    rejected = [first_counterexample("delta_dimer"), first_counterexample("bare_delta")]
    paths = candidate["paths"]
    result = {
        "schema": "genesis-g209-identical-input-probe-v1", "kernel_sha256": actual,
        "hypothesis": "Readiness protection renews before both input two and input three are enabled, using identical packets and no unused original support.",
        "contract": {
            "identical_inputs": "Exact species, indexed internal edges and named entry/continuation/output cuts, modulo local agent IDs.",
            "readiness": "Every enabled packet entry, including intermediate states, must face an exact core template.",
            "whole_protector": "For the dimer construction include the gamma core and helper; shape alone cannot establish renewal if its mapping uses an original reserved helper.",
            "protocol_tradeoff": "Dimers have no output boundary: both packet agents are consumed as fuel. Bare-token controls have a separate passive output boundary.",
            "no_external_rewiring": "Every post-initialization transition is Universe.rewrite; builders only prepare initial graphs.",
            "bounds": "Three packets; complete paths <=12 events, <=128 explored prefixes per exhaustive case. Rejected candidates stop at the first minimum-ID-schedule counterexample.",
        },
        "candidate": candidate, "controls": controls, "rejected_candidates": rejected,
        "summary": {
            "candidate_complete_paths": len(paths),
            "candidate_core_ready_paths": sum(p["all_enabled_inputs_core_ready"] for p in paths),
            "candidate_two_ready_reuses": sum(p["later_packets_observed"] == [2, 3] and p["all_enabled_inputs_core_ready"] for p in paths),
            "candidate_strict_whole_protector_renewal_paths": sum(p["all_later_whole_modules_without_reserve"] for p in paths),
            "candidate_event_records": sum(len(p["events"]) for p in paths),
            "total_retained_event_records": sum(len(p["events"]) for p in paths)
                + sum(len(p["events"]) for c in controls for p in c["paths"])
                + sum(len(c["counterexample"]["events"]) for c in rejected),
            "identical_input_core_readiness_supported": all(p["all_enabled_inputs_core_ready"] and p["all_inputs_consumed"] for p in paths),
            "self_renewing_whole_protection_demonstrated": bool(paths) and all(
                p["all_later_whole_modules_without_reserve"] and p["later_packets_observed"] == [2, 3]
                and p["all_enabled_inputs_core_ready"] and p["inputs_consumed_in_order"]
                and p["all_inputs_consumed"] and p["terminal"] and p["terminal_core_map"] is not None
                for p in paths),
        },
    }
    (ROOT / "g209_probe.json").write_bytes((json.dumps(result, sort_keys=True, indent=2) + "\n").encode("utf-8"))
    return result


if __name__ == "__main__":
    print(json.dumps(run()["summary"], indent=2))
