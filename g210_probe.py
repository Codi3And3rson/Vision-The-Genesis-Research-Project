"""G-210: native production of a proposed helper versus protected release.

One new two-loop architecture, identical two-delta packets, tiny complete
explorations and an explicit delayed-consumption witness. No kernel edits.
"""
import hashlib
import json
from pathlib import Path

import genesis_kernel
from genesis_kernel import Universe
from g207_interface import make_template, match_interface
from g209_probe import KERNEL_HASH, closed, native_event

ROOT = Path(__file__).resolve().parent


def build(n=3, cut=None):
    assert 1 <= n <= 3 and cut in (None, "helper", "input")
    u = Universe(capacity=64, fuel=64)
    core, helper = u.new_agent("gamma"), u.new_agent("gamma")
    for a in (core, helper):
        u.connect((a, 1), (a, 2))
    packets = []
    for _ in range(n):
        d, t = u.new_agent("delta"), u.new_agent("delta")
        u.connect((d, 2), (t, 0))
        packets.append([d, t])
    anchors = {}

    def cap(name, peer):
        a = u.new_agent("gamma")
        u.connect((a, 0), (a, 2))
        u.connect((a, 1), peer)
        anchors[name] = a

    for i, (_, t) in enumerate(packets):
        if i + 1 < n:
            d = packets[i + 1][0]
            u.connect((t, 2), (d, 0))
            u.connect((t, 1), (d, 1))
        else:
            cap("core_tail", (t, 2))
            cap("helper_tail", (t, 1))
    if cut == "input":
        cap("blocked_core", (core, 0))
        cap("blocked_input", (packets[0][0], 0))
    else:
        u.connect((core, 0), (packets[0][0], 0))
    if cut == "helper":
        cap("blocked_helper", (helper, 0))
        cap("blocked_return", (packets[0][0], 1))
    else:
        u.connect((helper, 0), (packets[0][0], 1))
    closed(u)
    codes = []
    for d, t in packets:
        local = {d: 0, t: 1}
        template = make_template(u, [d, t], {
            "core_in": (d, 0), "helper_in": (d, 1),
            "core_out": (t, 2), "helper_out": (t, 1)})
        codes.append({
            "species": [u.agents[d], u.agents[t]],
            "internal_wires": sorted(sorted([[local[a], p], [local[b], q]])
                                     for (a, p), (b, q) in template["internal_wires"]),
            "slots": {name: [local[a], p] for name, (a, p) in template["slots"].items()},
        })
    assert all(code == codes[0] for code in codes)
    roles = {"core": core, "helper": helper, "packets": packets,
             "anchors": anchors, "packet_codes": codes,
             "module_template": make_template(u, [core, helper],
                                               {"core": (core, 0), "helper": (helper, 0)})}
    return u, roles


def at_boundary(u, roles, index, original_ids):
    """Both role loops, all cuts, provenance, and the full live-agent partition."""
    packets = roles["packets"]
    if index < len(packets):
        d = packets[index][0]
        outside = {"core": (d, 0), "helper": (d, 1)}
    else:
        outside = {name: (roles["anchors"][name + "_tail"], 1) for name in ("core", "helper")}
    context = {a for packet in packets for a in packet} | set(roles["anchors"].values())
    mapping = match_interface(roles["module_template"], u, outside, context)
    proposed = {name: u.wires.get(port) for name, port in outside.items()}
    loop_ready = {name: peer is not None and peer[1] == 0 and u.agents.get(peer[0]) == "gamma"
                  and u.wires.get((peer[0], 1)) == (peer[0], 2) for name, peer in proposed.items()}
    newborn = {name: peer is not None and peer[0] not in original_ids for name, peer in proposed.items()}
    future = {a for packet in packets[index:] for a in packet}
    untouched_packets = all(u.agents.get(d) == "delta" and u.agents.get(t) == "delta"
                            and u.wires.get((d, 2)) == (t, 0) for d, t in packets[index:])
    expected = (set(mapping.values()) if mapping else set()) | future | set(roles["anchors"].values())
    exact_partition = mapping is not None and set(u.agents) == expected and untouched_packets
    native = mapping is not None and not (set(mapping.values()) & original_ids)
    return {"packet": index + 1 if index < len(packets) else None,
            "module_map": mapping, "proposed_role_ports": proposed,
            "role_loop_ready": loop_ready, "role_newborn": newborn,
            "exact_agent_partition": exact_partition, "module_all_newborn": native,
            "restored_native_module": exact_partition and native}


def enabled_inputs(u, roles, original_ids):
    rows = []
    for i, (d, _) in enumerate(roles["packets"]):
        pair = next((p for p in u.active_pairs() if d in p), None)
        if pair is not None:
            rows.append({"pair": list(pair), **at_boundary(u, roles, i, original_ids)})
    return rows


def replay(initial, roles, trace):
    u = Universe.from_state(initial)
    original = {a for a, _ in initial["agents"]}
    events, checkpoints = [], [{"after": 0, "enabled": enabled_inputs(u, roles, original)}]
    for pair in trace:
        events.append(native_event(u, pair))
        checkpoints.append({"after": len(events), "enabled": enabled_inputs(u, roles, original)})
    later = [{"after": c["after"], **r} for c in checkpoints for r in c["enabled"]
             if r["packet"] > 1]
    final_boundary = at_boundary(u, roles, len(roles["packets"]), original)
    restored = [{"after": r["after"], "packet": r["packet"], "module_map": r["module_map"]}
                for r in later if r["restored_native_module"]]
    if final_boundary["restored_native_module"]:
        restored.append({"after": len(events), "packet": None, "module_map": final_boundary["module_map"]})
    return {"events": events, "checkpoints": checkpoints, "final": u.state(),
            "terminal": not u.active_pairs(), "final_boundary": final_boundary,
            "later_enabled_states": later,
            "premature_enabled_states": [r for r in later if not r["restored_native_module"]],
            "restored_boundaries": restored,
            "original_helper_consumed": roles["helper"] not in u.agents,
            "ledger": {"initial_agents": len(initial["agents"]),
                       "births": sum(len(e["born"]) for e in events),
                       "consumptions": sum(len(e["consumed"]) for e in events),
                       "final_agents": len(u.agents)}}


def explore(n=3, cut=None, stop_at_release=True):
    start, roles = build(n, cut)
    initial = start.state()
    original = set(start.agents)
    paths, prefixes = [], 0

    def visit(u, trace):
        nonlocal prefixes
        prefixes += 1
        assert prefixes <= 128 and len(trace) <= 8, "Focused probe bound reached"
        released = any(r["packet"] > 1 for r in enabled_inputs(u, roles, original))
        pairs = u.active_pairs()
        if (stop_at_release and released) or not pairs:
            path = replay(initial, roles, trace)
            path["stopped_at"] = "first_later_input_enabled" if stop_at_release and released else "terminal"
            paths.append(path)
            return
        for pair in pairs:
            child = Universe.from_state(u.state())
            native_event(child, pair)
            visit(child, trace + [list(pair)])

    visit(start, [])
    return {"packets": n, "cut": cut, "stop_at_release": stop_at_release,
            "initial": initial, "roles": roles, "visited_prefixes": prefixes, "paths": paths}


def delayed_witness():
    """A legal chosen ordering; premature enabled states remain in its record."""
    u, roles = build(3)
    trace = [[1, 3], [2, 13], [11, 12], [4, 14], [15, 16],
             [5, 18], [17, 21], [19, 20], [6, 22], [23, 24],
             [7, 26], [25, 29], [27, 28], [8, 30], [31, 32]]
    return {"initial": u.state(), "roles": roles, "path": replay(u.state(), roles, trace)}


def run():
    actual = hashlib.sha256(Path(genesis_kernel.__file__).read_bytes()).hexdigest()
    assert actual == KERNEL_HASH, "Founding kernel changed"
    isolated = explore(1, stop_at_release=False)
    release = explore(3)
    disabled = explore(3, cut="helper")
    blocked = explore(3, cut="input")
    witness = delayed_witness()
    all_paths = [p for c in (isolated, release, disabled, blocked) for p in c["paths"]] + [witness["path"]]
    result = {
        "schema": "genesis-g210-native-helper-probe-v1", "kernel_sha256": actual,
        "hypothesis": "The complete two-loop candidate, including a native-born helper, is restored before the next identical two-delta packet is enabled.",
        "contract": {
            "architecture_change": "The proposed helper is a gamma loop, not the three-cut collector of G-209. Its readiness function must be tested, not inferred from its name.",
            "identical_packets": "Each packet has only two deltas D,T, internal D.2--T.0, entry D.0/D.1, continuation T.2/T.1; no separate product output.",
            "no_helper_bank": "Only two functional gammas exist initially, independent of packet count. Other initial gammas are inert anchors excluded from every module match. All packet agents are delta.",
            "readiness": "At each later-input enabled state both labelled loop roles must be newborn and exact, with only untouched current/future packets and fixed anchors outside the module.",
            "runtime": "Only Universe.rewrite mutates a live run. Cuts and caps are alternative initial graphs, not interventions during a run.",
            "scope": "All schedules for one isolated cycle; all prefixes to first later input enabled for three-packet cases; one explicitly chosen three-cycle witness. Complete three-packet schedules are not enumerated.",
            "bounds": "Exhaustive explorations: at most 8 events and 128 prefixes per case; chosen witness: exactly 15 events. Capacity/fuel 64 throughout.",
        },
        "isolated_cycle": isolated, "release_frontier": release,
        "helper_disabled": disabled, "input_blocked": blocked, "delayed_witness": witness,
        "summary": {
            "isolated_complete_paths": len(isolated["paths"]),
            "isolated_native_whole_module_returns": sum(p["terminal"] and p["final_boundary"]["restored_native_module"] for p in isolated["paths"]),
            "first_release_prefixes": len(release["paths"]),
            "ready_first_release_prefixes": sum(p["stopped_at"] == "first_later_input_enabled" and not p["premature_enabled_states"] for p in release["paths"]),
            "helper_disabled_release_prefixes": sum(p["stopped_at"] == "first_later_input_enabled" for p in disabled["paths"]),
            "delayed_witness_restoration_events": [r["after"] for r in witness["path"]["restored_boundaries"]],
            "delayed_witness_has_premature_enabled_states": bool(witness["path"]["premature_enabled_states"]),
            "total_retained_event_records": sum(len(p["events"]) for p in all_paths),
            "native_two_role_regeneration_demonstrated": bool(isolated["paths"]) and all(p["terminal"] and p["final_boundary"]["restored_native_module"] for p in isolated["paths"]),
            "protected_helper_renewal_demonstrated": bool(release["paths"]) and all(
                p["stopped_at"] == "first_later_input_enabled" and bool(p["later_enabled_states"])
                and not p["premature_enabled_states"] for p in release["paths"]),
        },
    }
    (ROOT / "g210_probe.json").write_bytes((json.dumps(result, sort_keys=True, indent=2) + "\n").encode("utf-8"))
    return result


if __name__ == "__main__":
    print(json.dumps(run()["summary"], indent=2))
