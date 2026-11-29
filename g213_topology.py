"""G-213: a branching native gate, copied as part of a five-gamma module.

Only build() prepares wiring. Live transitions use the unchanged native kernel.
Observations never select, suppress, or enable interactions.
"""
from genesis_kernel import Universe
from g207_interface import make_template, match_interface
from g209_probe import closed, native_event


def build(packet_count=2):
    assert packet_count >= 1
    u = Universe(capacity=256, fuel=256)
    c, h, a, left, right = [u.new_agent("gamma") for _ in range(5)]
    for g in (c, h):
        u.connect((g, 1), (g, 2))
    u.connect((a, 1), (left, 0))
    u.connect((a, 2), (right, 0))
    body = {"core": (c, 0), "helper": (h, 0), "gate_root": (a, 0),
            "left1": (left, 1), "left2": (left, 2),
            "right1": (right, 1), "right2": (right, 2)}
    packets, entries, exits, internals = [], [], [], []
    for _ in range(packet_count):
        d, t, k, r, x, y, z, w = [u.new_agent("delta") for _ in range(8)]
        packets.append([d, t, k, r, x, y, z, w])
        wires = [((d, 2), (t, 0)), ((t, 1), (k, 0)), ((r, 1), (k, 1)),
                 ((x, 1), (t, 2)), ((y, 1), (r, 2))]
        for p, q in wires:
            u.connect(p, q)
        internals.append(wires)
        entries.append({"core": (d, 0), "helper": (d, 1), "gate_root": (r, 0),
                        "left1": (x, 0), "left2": (y, 0),
                        "right1": (z, 0), "right2": (w, 0)})
        exits.append({"core": (w, 1), "helper": (k, 2), "gate_root": (z, 1),
                      "left1": (x, 2), "left2": (y, 2),
                      "right1": (z, 2), "right2": (w, 2)})
    for name, port in body.items():
        u.connect(port, entries[0][name])
        for i in range(packet_count - 1):
            u.connect(exits[i][name], entries[i + 1][name])
    anchors = {}
    for name, port in exits[-1].items():
        g = u.new_agent("gamma")
        u.connect((g, 0), (g, 2))
        u.connect((g, 1), port)
        anchors[name] = g
    codes = []
    for i, packet in enumerate(packets):
        local = {g: j for j, g in enumerate(packet)}
        slots = {"in_" + name: p for name, p in entries[i].items()}
        slots.update({"out_" + name: p for name, p in exits[i].items()})
        template = make_template(u, packet, slots)
        codes.append({"species": [u.agents[g] for g in packet],
                      "internal_wires": sorted(sorted([[local[a], p], [local[b], q]])
                                               for (a, p), (b, q) in template["internal_wires"]),
                      "slots": {name: [local[a], p] for name, (a, p) in template["slots"].items()}})
    assert all(code == codes[0] for code in codes)
    closed(u)
    return u, {"module": [c, h, a, left, right], "packets": packets,
               "entries": entries, "exits": exits, "internal_wires": internals,
               "anchors": anchors, "packet_codes": codes,
               "module_template": make_template(u, [c, h, a, left, right], body)}


def observe(u, roles):
    packets = {a for packet in roles["packets"] for a in packet}
    anchors = set(roles["anchors"].values())
    context = packets | anchors
    active = u.active_pairs()
    boundaries = []
    for i in range(1, len(roles["packets"]) + 1):
        tail = {a for packet in roles["packets"][i:] for a in packet}
        outside = roles["entries"][i] if i < len(roles["packets"]) else {
            name: (a, 1) for name, a in roles["anchors"].items()}
        mapping = match_interface(roles["module_template"], u, outside, context)
        intact = all(u.agents.get(a) == "delta" for a in tail) and all(
            u.wires.get(tuple(p)) == tuple(q)
            for row in roles["internal_wires"][i:] for p, q in row)
        # Also check all untouched downstream packet-to-packet links.
        intact = intact and all(u.wires.get(tuple(roles["exits"][j][name])) == tuple(port)
            for j in range(i, len(roles["packets"]) - 1)
            for name, port in roles["entries"][j + 1].items())
        exact = mapping is not None and intact and set(u.agents) == set(mapping.values()) | tail | anchors
        boundaries.append({"after_packet": i, "exact": exact, "map": mapping,
                           "tail_intact": intact,
                           "original_module_gone": not (set(roles["module"]) & set(u.agents)),
                           "active_tail_pairs": [list(p) for p in active if set(p) & tail]})
    return {"boundaries": boundaries, "terminal": not active,
            "packets_consumed": not (packets & set(u.agents)),
            "terminal_ready": boundaries[-1]["exact"]}


def replay(initial, roles, trace):
    u = Universe.from_state(initial)
    admitted = [False] * (len(roles["packets"]) - 1)
    unsafe = False
    events, checkpoints = [], []
    for index in range(len(trace) + 1):
        o = observe(u, roles)
        for j, row in enumerate(o["boundaries"][:-1]):
            admitted[j] |= row["exact"]
            unsafe |= bool(row["active_tail_pairs"]) and not admitted[j]
        checkpoints.append({"after": index, **o, "admitted": admitted[:], "unsafe_history": unsafe})
        if index < len(trace):
            events.append(native_event(u, trace[index]))
    return {"events": events, "checkpoints": checkpoints, "final": u.state(),
            "ledger": {"initial_agents": len(initial["agents"]),
                       "births": sum(len(e["born"]) for e in events),
                       "consumptions": sum(len(e["consumed"]) for e in events),
                       "final_agents": len(u.agents)}}
