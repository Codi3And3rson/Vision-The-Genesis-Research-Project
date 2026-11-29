"""Focused convergence probe; reuses the G-213 exhaustive native explorer.

Builder substitution is scoped to preparing an initial graph. The unchanged
explorer includes every active pair and never modifies a running net's wires.
"""
import json
from pathlib import Path
from unittest.mock import patch

from genesis_kernel import Universe
from g207_interface import make_template
from g209_probe import native_event, closed
from g213_topology import build as baseline_build, replay
from g213_explore import audit
from g214_integrated import build as integrated_build

ROOT = Path(__file__).resolve().parent


def coupled_build(mode, packet_count=2):
    """The two alternative perfect matchings on C/H's four auxiliary ports."""
    assert mode in ("parallel", "crossed")
    source, roles = baseline_build(packet_count)
    state = source.state()
    c, h = roles["module"][:2]
    state["wires"] = [e for e in state["wires"] if e not in (
        [[c, 1], [c, 2]], [[h, 1], [h, 2]])]
    ports = (1, 2) if mode == "parallel" else (2, 1)
    state["wires"] += [[[c, p], [h, q]] for p, q in zip((1, 2), ports)]
    u = Universe.from_state(state)
    roles["module_template"] = make_template(u, roles["module"], roles["module_template"]["slots"])
    closed(u)
    return u, roles


def explore(builder):
    # Sequential use only. Patch the imported constructor, never Universe,
    # rewrite(), active_pairs(), observations, or scheduler behavior.
    with patch("g213_explore.build", builder):
        return audit(packet_count=2)


def local_obstructions():
    u, roles = baseline_build()
    initial = u.state()
    first = native_event(u, (1, 6))
    p, q, r, s = first["born"]
    native_event(u, (p, q))
    component = {2, r}
    assert all(b in component for (a, _), (b, _) in u.wires.items() if a in component)
    isolated = replay(initial, roles, [(1, 6), (p, q)])
    prior = json.loads((ROOT / "g213_evidence.json").read_text())
    safe = next(w["trace"] for w in prior["witnesses"] if not w["classification"]["unsafe"])
    # Retain a legal native prefix that finishes all interface restoration but
    # leaves the disconnected old-helper cleanup pending. This is a negative
    # witness, not a policy used in any positive or exhaustive test.
    trace = [e["pair"] for e in safe["events"][:16] if 2 not in e["consumed"]]
    cleanup_counter = replay(initial, roles, trace)
    boundary = cleanup_counter["checkpoints"][-1]["boundaries"][0]
    assert boundary["map"] is not None and not boundary["exact"] and boundary["active_tail_pairs"]
    frozen = {}
    for mode in ("parallel", "crossed"):
        v, vr = coupled_build(mode)
        start = v.state()
        e = native_event(v, (1, 6))
        p, q, r, s = e["born"]
        native_event(v, (2, r))
        assert all(v.wires[(a, 0)][0] in (p, q) and v.wires[(a, 0)][1] > 0 for a in (p, q))
        frozen[mode] = {"principals": {str(a): list(v.wires[(a, 0)]) for a in (p, q)},
                        "trace": replay(start, vr, [(1, 6), (2, r)])}
    return {"detached_cleanup": {"agents": sorted(component), "trace": isolated},
            "cleanup_only_counterexample": cleanup_counter, "frozen_auxiliary_cycles": frozen}


def residual_convergence(graph):
    """Read-only extraction of the remaining four-leaf completion square.

All states come from the unfiltered complete graph. No operation is disabled.
"""
    assert graph["complete"]
    states, rows, unsafe_frontier = [], [], []
    roles = graph["roles"]
    anchors = set(roles["anchors"].values())
    first = roles["packets"][0]
    hport = tuple(roles["entries"][1]["helper"])
    for node in graph["nodes"]:
        parent = node["parent"]
        if parent is None:
            u = Universe.from_state(graph["initial"])
        else:
            u = Universe.from_state(states[parent["from"]].state())
            native_event(u, parent["pair"])
        states.append(u)
        b = node["boundaries"][0]
        if b["tail_intact"] and b["active_tail_pairs"] and not b["exact"]:
            unsafe_frontier.append(node["id"])
        gammas = {a for a, s in u.agents.items() if s == "gamma"} - anchors
        if not b["tail_intact"] or len(gammas) != 5 or set(roles["module"]) & set(u.agents):
            continue
        hp = u.wires.get(hport)
        if hp is None or hp[1] != 2 or hp[0] not in gammas:
            continue
        h = hp[0]
        a, ap = u.wires[(h, 1)]
        left, lp = u.wires[(a, 1)]
        right, rp = u.wires[(a, 2)]
        tree = {h, a, left, right}
        if (ap, lp, rp) != (0, 0, 0) or len(tree) != 4 or not tree <= gammas:
            continue
        c = next(iter(gammas - tree))
        if u.wires.get((c, 1)) != (c, 2):
            continue
        pending = {name for name, agent in zip(("D", "T", "R", "S", "X", "Y", "Z", "W"), first)
                   if agent in u.agents}
        assert pending <= {"X", "Y", "Z", "W"}
        completed = {"X", "Y", "Z", "W"} - pending
        active = {a for pair in b["active_tail_pairs"] for a in pair}
        core = roles["entries"][1]["core"][0] in active
        gate = roles["entries"][1]["gate_root"][0] in active
        assert core == ({"X", "W"} <= completed)
        assert gate == ({"Y", "Z"} <= completed)
        assert b["exact"] == (not pending)
        assert len(u.agents) == 20 + 2 * len(pending)
        rows.append({"node": node["id"], "events": node["depth"],
                     "completed_leaves": sorted(completed), "pending_leaves": sorted(pending),
                     "core_enabled": core, "gate_entry_enabled": gate, "exact_boundary": b["exact"],
                     "remaining_agents": len(u.agents)})
    assert len(rows) == 16 and len({tuple(row["completed_leaves"]) for row in rows}) == 16
    assert set(unsafe_frontier) <= {row["node"] for row in rows}
    base = next(row for row in rows if not row["completed_leaves"])
    node, trace = graph["nodes"][base["node"]], []
    while node["parent"] is not None:
        trace.append(node["parent"]["pair"])
        node = graph["nodes"][node["parent"]["from"]]
    return {"domain": "Intact future packet; all old module agents gone; exactly the renewed core loop and four-Gamma helper/tree skeleton remain as non-anchor Gammas, with helper port attached.",
            "rows": rows, "unsafe_intact_frontier_nodes": unsafe_frontier,
            "all_first_unsafe_exposures_covered": True,
            "base_witness": replay(graph["initial"], roles, list(reversed(trace))),
            "native_release_formula": {"core": "X and W", "gate_entry": "Y and Z", "exact_renewal": "X and Y and Z and W"}}


def run():
    results = {"integrated": explore(integrated_build)}
    for mode in ("parallel", "crossed"):
        results["coupled_" + mode] = explore(lambda packet_count, mode=mode: coupled_build(mode, packet_count))
    graphs = {name: result.pop("graph") for name, result in results.items()}
    evidence = {"schema": "genesis-g214-convergence-v1", "experiments": results,
                "local_obstructions": local_obstructions(),
                "residual_convergence": residual_convergence(graphs["integrated"]),
                "contract": "Exact whole-module interface, all required material retired, intact future inputs, every functional blocker renewed. Any enabled future-packet interaction before the exact boundary is unsafe. No relaxation."}
    return graphs, evidence


if __name__ == "__main__":
    graphs, evidence = run()
    (ROOT / "g214_graphs.json").write_text(json.dumps(graphs, sort_keys=True, separators=(",", ":")) + "\n", encoding="utf-8", newline="\n")
    (ROOT / "g214_evidence.json").write_text(json.dumps(evidence, sort_keys=True, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({name: result["summary"] for name, result in evidence["experiments"].items()}, indent=2))
