"""G-214 candidate: integrate helper retirement into the native gate tree.

Five Gamma module agents, eight Delta agents per identical packet, seven cuts.
There are no additional blocking agents. All wiring is prepared in build().
"""
from genesis_kernel import Universe
from g207_interface import make_template
from g209_probe import closed, native_event
from g213_topology import observe, replay


def build(packet_count=2):
    assert packet_count >= 1
    u = Universe(capacity=256, fuel=256)
    c, h, a, left, right = [u.new_agent("gamma") for _ in range(5)]
    u.connect((c, 1), (c, 2))
    u.connect((h, 1), (a, 0))
    u.connect((a, 1), (left, 0))
    u.connect((a, 2), (right, 0))
    body = {"core": (c, 0), "gate_root": (h, 0), "helper": (h, 2),
            "left1": (left, 1), "left2": (left, 2),
            "right1": (right, 1), "right2": (right, 2)}
    packets, entries, exits, internals = [], [], [], []
    for _ in range(packet_count):
        d, t, r, s, x, y, z, w = [u.new_agent("delta") for _ in range(8)]
        packets.append([d, t, r, s, x, y, z, w])
        wires = [((d, 1), (r, 1)), ((d, 2), (t, 0)), ((t, 1), (s, 1)),
                 ((t, 2), (x, 1)), ((r, 2), (y, 1))]
        for p, q in wires:
            u.connect(p, q)
        internals.append(wires)
        entries.append({"core": (d, 0), "gate_root": (r, 0), "helper": (s, 0),
                        "left1": (x, 0), "left2": (y, 0),
                        "right1": (z, 0), "right2": (w, 0)})
        exits.append({"core": (w, 1), "gate_root": (z, 1), "helper": (s, 2),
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


if __name__ == "__main__":
    from collections import Counter
    for n in (1, 2):
        u, roles = build(n)
        initial, trace = u.state(), []
        while u.active_pairs():
            pair = u.active_pairs()[0]
            trace.append(pair)
            native_event(u, pair)
            assert len(trace) < 100
        record = replay(initial, roles, trace)
        print("packets", n, "events", len(trace), "rules", Counter(e["rule"] for e in record["events"]))
        print("boundaries", [c["after"] for c in record["checkpoints"] if any(b["exact"] for b in c["boundaries"])])
        print("first_unsafe", next((c["after"] for c in record["checkpoints"] if c["unsafe_history"]), None))
        print("final", observe(u, roles), "trace", trace)
