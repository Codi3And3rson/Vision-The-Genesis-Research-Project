"""Preserve the two-event counterexample to a local internal blocker attempt.

This is a separately prepared graph, not a complete recurrent-interface design.
It is rejected before any claim about blocker renewal can be made.
"""
from genesis_kernel import Universe
from g207_interface import make_template
from g209_probe import closed, native_event
from g211_copy_probe import build as base_build


def run():
    u, roles = base_build()
    a = roles["gate"]
    r, s = roles["packets"][0][3:5]
    nr = roles["packets"][1][3]
    # All edits are preparation, before the first native interaction.
    for p in ((a, 1), (r, 2)):
        q = u.wires.pop(p)
        del u.wires[q]
    blocker = u.new_agent("gamma")
    u.connect((a, 1), (blocker, 0))
    u.connect((blocker, 2), (r, 2))
    u.connect((blocker, 1), (nr, 0))
    cap = u.new_agent("gamma")
    u.connect((cap, 0), (cap, 2))
    u.connect((cap, 1), (s, 0))
    closed(u)
    template = make_template(u, [roles["core"], roles["helper"], a, blocker], {
        "core": (roles["core"], 0), "helper": (roles["helper"], 0),
        "gate_entry": (a, 0), "gate_aux": (a, 2),
        "blocker_next": (blocker, 1), "blocker_trigger": (blocker, 2)})
    initial = u.state()
    events = [native_event(u, (a, r))]
    pair = next(p for p in u.active_pairs() if blocker in p)
    events.append(native_event(u, pair))
    future = set(roles["packets"][1])
    enabled = [list(p) for p in u.active_pairs() if set(p) & future]
    assert enabled and all(e["rule"] == "gamma-delta" for e in events)
    nd = roles["packets"][1][0]
    core_peer = u.wires[(nd, 0)]
    helper_peer = u.wires[(nd, 1)]
    assert core_peer[1] != 0 and helper_peer[1] != 0
    return {"initial": initial, "roles": roles, "blocker": blocker,
            "extra_passive_anchor": cap, "initial_whole_module_template": template,
            "events": events, "final": u.state(), "future_active_pairs": enabled,
            "next_core_peer": core_peer, "next_helper_peer": helper_peer,
            "original_core_helper_untouched": all(g in u.agents for g in (roles["core"], roles["helper"])),
            "scope": "A single blocker principal is internal to the original gate, with no blocker-copy input of its own. Its native commutation still exposes the future R principal after two events. No repeated six-cut interface or liveness result is claimed for this rejected local insertion."}
