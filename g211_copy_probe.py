"""A true three-port gate copier in a uniform six-delta packet protocol.

Two local copy orders, one legal whole-module return, and one premature-entry
counterexample. This file writes no artifacts and contains no graph search.
"""
from genesis_kernel import Universe
from g207_interface import make_template, match_interface
from g209_probe import closed, native_event


def build():
    u = Universe(capacity=80, fuel=80)
    c, h, a = [u.new_agent("gamma") for _ in range(3)]
    for g in (c, h):
        u.connect((g, 1), (g, 2))
    packets, codes = [], []
    for _ in range(2):
        d, t, b, r, s, v = [u.new_agent("delta") for _ in range(6)]
        packet = [d, t, b, r, s, v]
        for p, q in [((d, 2), (t, 0)), ((t, 1), (b, 0)),
                     ((r, 1), (b, 1)), ((s, 1), (t, 2))]:
            u.connect(p, q)
        packets.append(packet)
    entries, exits = [], []
    for d, t, b, r, s, v in packets:
        entries.append({"core": (d, 0), "helper": (d, 1),
                        "gate0": (r, 0), "gate1": (s, 0), "gate2": (v, 0)})
        exits.append({"core": (v, 1), "helper": (b, 2),
                      "gate0": (r, 2), "gate1": (s, 2), "gate2": (v, 2)})
    body = {"core": (c, 0), "helper": (h, 0), "gate0": (a, 0), "gate1": (a, 1), "gate2": (a, 2)}
    for name, port in body.items():
        u.connect(port, entries[0][name])
        u.connect(exits[0][name], entries[1][name])
    anchors = {}
    for name, port in exits[1].items():
        g = u.new_agent("gamma")
        u.connect((g, 0), (g, 2))
        u.connect((g, 1), port)
        anchors[name] = g
    for i, packet in enumerate(packets):
        local = {g: j for j, g in enumerate(packet)}
        slots = {"in_" + name: port for name, port in entries[i].items()}
        slots.update({"out_" + name: port for name, port in exits[i].items()})
        template = make_template(u, packet, slots)
        codes.append({"species": [u.agents[g] for g in packet],
                      "internal_wires": sorted(sorted([[local[x], p], [local[y], q]])
                                               for (x, p), (y, q) in template["internal_wires"]),
                      "slots": {name: [local[g], p] for name, (g, p) in template["slots"].items()}})
    assert codes[0] == codes[1]
    closed(u)
    return u, {"core": c, "helper": h, "gate": a, "packets": packets,
               "entries": entries, "exits": exits, "anchors": anchors, "packet_codes": codes,
               "module_template": make_template(u, [c, h, a], body),
               "gate_template": make_template(u, [a], {"gate0": (a, 0), "gate1": (a, 1), "gate2": (a, 2)})}


def observe(u, roles, original):
    future = set(roles["packets"][1])
    all_packets = {g for packet in roles["packets"] for g in packet}
    context = all_packets | set(roles["anchors"].values())
    mapping = match_interface(roles["module_template"], u, roles["entries"][1], context)
    d, t, b, r, s, v = roles["packets"][1]
    intact = all(u.agents.get(g) == "delta" for g in future) and all(
        u.wires.get(p) == q for p, q in [((d, 2), (t, 0)), ((t, 1), (b, 0)),
                                       ((r, 1), (b, 1)), ((s, 1), (t, 2))])
    exact = (mapping is not None and intact and not (set(mapping.values()) & original)
             and set(u.agents) == set(mapping.values()) | future | set(roles["anchors"].values()))
    _, ct, cb, _, _, _ = roles["packets"][0]
    current_gate = match_interface(roles["gate_template"], u,
                                  {"gate0": (cb, 1), "gate1": (ct, 2), "gate2": (d, 0)}, context)
    next_gate = match_interface(roles["gate_template"], u,
                               {name: roles["entries"][1][name] for name in ("gate0", "gate1", "gate2")}, context)
    future_pairs = [list(pair) for pair in u.active_pairs() if set(pair) & future]
    return {"future_packet_active_pairs": future_pairs,
            "main_header_enabled": any(d in pair for pair in future_pairs),
            "future_packet_untouched": intact, "whole_module_map": mapping,
            "exact_native_module_return": exact,
            "current_gate_copy_map": current_gate, "next_gate_copy_map": next_gate,
            "both_gate_copies_native": current_gate is not None and next_gate is not None
                and not ((set(current_gate.values()) | set(next_gate.values())) & original)}


def replay(initial, roles, trace):
    u = Universe.from_state(initial)
    original = set(u.agents)
    events, checkpoints = [], [{"after": 0, "state": observe(u, roles, original)}]
    for pair in trace:
        events.append(native_event(u, pair))
        checkpoints.append({"after": len(events), "state": observe(u, roles, original)})
    return {"events": events, "checkpoints": checkpoints, "final": u.state(),
            "premature_future_entry_events": [row["after"] for row in checkpoints
                if row["state"]["future_packet_active_pairs"] and not row["state"]["exact_native_module_return"]],
            "ledger": {"initial_agents": len(initial["agents"]),
                       "births": sum(len(e["born"]) for e in events),
                       "consumptions": sum(len(e["consumed"]) for e in events),
                       "final_agents": len(u.agents)}}


def run():
    u, roles = build()
    initial = u.state()
    # Gate copying: A-R commutation and the two independent auxiliary DD steps.
    copies = [replay(initial, roles, trace) for trace in (
        [[3, 7], [8, 21], [9, 22]], [[3, 7], [9, 22], [8, 21]])]
    assert all(p["checkpoints"][-1]["state"]["both_gate_copies_native"] for p in copies)
    counterexample = replay(initial, roles, [[3, 7]])
    assert counterexample["premature_future_entry_events"] == [1]
    # Choose current-packet interactions only. This is an explicit favorable
    # schedule, NOT an internal gate: every forbidden-early enabled pair is logged.
    state, trace = Universe.from_state(initial), []
    future = set(roles["packets"][1])
    for _ in range(11):
        pairs = [pair for pair in state.active_pairs() if not (set(pair) & future)]
        assert pairs
        pair = min(pairs)
        native_event(state, pair)
        trace.append(list(pair))
    witness = replay(initial, roles, trace)
    assert witness["checkpoints"][-1]["state"]["exact_native_module_return"]
    assert witness["premature_future_entry_events"]
    return {"initial": initial, "roles": roles, "copy_witnesses": copies,
            "counterexample": counterexample, "whole_return_witness": witness,
            "scope": "The full five-cut module interface repeats with identical six-delta packets. Each packet has two connected components. All future-packet principal interactions count as input activity, including its gate-copy entry; main-header gating alone is insufficient.",
            "summary": {"exact_gate_copy_witnesses": len(copies),
                        "whole_native_module_return_events": len(witness["events"]),
                        "whole_native_module_return": witness["checkpoints"][-1]["state"]["exact_native_module_return"],
                        "earliest_retained_premature_entry_events": len(counterexample["events"]),
                        "protected_all_entry_handoff": not bool(counterexample["premature_future_entry_events"]),
                        "retained_event_records": sum(len(p["events"]) for p in copies) + len(counterexample["events"]) + len(witness["events"])}}
