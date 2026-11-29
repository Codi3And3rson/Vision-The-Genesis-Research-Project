"""Complete native exploration modulo fresh-agent identifier renaming.

Original agents remain individually labelled. Every active pair is retained,
including parallel edges to the same quotient state. No partial-order pruning.
"""
from collections import Counter, deque
from functools import lru_cache

from genesis_kernel import Universe, digest, ARITY
from g209_probe import native_event
from g213_topology import build, observe, replay


def canonical(u, original_limit):
    def rooted(root):
        order, labels, rows = [root], {root: 0}, []
        for a in order:
            row = [u.agents[a], a if a <= original_limit else 0]
            for p in range(ARITY[u.agents[a]] + 1):
                b, q = u.wires[(a, p)]
                if b not in labels:
                    labels[b] = len(order)
                    order.append(b)
                row.append((labels[b], q))
            rows.append(tuple(row))
        return tuple(rows), order

    unseen, components = set(u.agents), []
    while unseen:
        _, component = rooted(min(unseen))
        unseen.difference_update(component)
        old = [a for a in component if a <= original_limit]
        # A labelled component has a unique invariant root. For an entirely
        # fresh component, minimize over every root, preserving port indices.
        code, order = rooted(min(old)) if old else min(rooted(a) for a in component)
        components.append((code, order))
    components.sort()
    ordered = [a for _, order in components for a in order]
    key = (u.tick, u.fuel, u.next_id, tuple(code for code, _ in components))
    return key, ordered


def lift_trace(initial, representatives, graph, edges):
    """Lift quotient edges to actual native IDs; never relabel a live graph."""
    u = Universe.from_state(initial)
    limit = initial["next_id"] - 1
    trace, node_id = [], 0
    for edge_index in edges:
        source = representatives[node_id]
        key_a, order_a = canonical(source, limit)
        key_b, order_b = canonical(u, limit)
        assert key_a == key_b
        mapping = dict(zip(order_a, order_b))
        edge = graph["nodes"][node_id]["edges"][edge_index]
        pair = sorted(mapping[a] for a in edge["pair"])
        native_event(u, pair)
        trace.append(pair)
        node_id = edge["to"]
    return trace


def audit(packet_count=2, max_states=50000, max_events=64):
    start, roles = build(packet_count)
    initial, limit = start.state(), start.next_id - 1
    states, parents = [start], [None]
    ids = {canonical(start, limit)[0]: 0}
    nodes, cutoffs = [], []
    index, peak = 0, len(start.agents)
    while index < len(states):
        u = states[index]
        o = observe(u, roles)
        node = {"id": index, "depth": u.tick, "digest": digest(u.state()),
                "parent": parents[index], **o, "edges": []}
        nodes.append(node)
        pairs = u.active_pairs()
        if pairs and u.tick >= max_events:
            cutoffs.append({"node": index, "reason": "event_bound"})
            break
        for pair in pairs:
            child = Universe.from_state(u.state())
            native_event(child, pair)
            peak = max(peak, len(child.agents))
            key, _ = canonical(child, limit)
            if key not in ids:
                if len(states) >= max_states:
                    cutoffs.append({"node": index, "reason": "state_bound"})
                    break
                ids[key] = len(states)
                parents.append({"from": index, "pair": list(pair)})
                states.append(child)
            target = ids[key]
            assert states[target].tick == u.tick + 1
            node["edges"].append({"pair": list(pair), "to": target})
        if cutoffs:
            break
        index += 1
    complete = not cutoffs and len(nodes) == len(states)
    graph = {"initial": initial, "roles": roles, "complete": complete,
             "quotient": "Exact port/species isomorphism fixing every original agent ID; only fresh IDs may be renamed. Tick, fuel and next_id are retained. Every active-pair edge and its multiplicity is retained.",
             "history": "At each state admit boundary i if exact; an active pair touching its remaining input tail before that boundary has ever been admitted is unsafe.",
             "nodes": nodes,
             "unexpanded_states": {str(i): states[i].state() for i in range(len(nodes), len(states))}}
    summary = {"packets": packet_count, "complete": complete, "cutoffs": cutoffs,
               "bounds": {"states": max_states, "events": max_events},
               "states": len(states), "expanded": len(nodes),
               "edges": sum(len(n["edges"]) for n in nodes),
               "max_depth": max(u.tick for u in states), "peak_agents": peak}
    result = {"summary": summary, "graph": graph, "witnesses": []}
    if not complete:
        return result

    def update(n, admitted, unsafe, interface_only=False):
        for j, b in enumerate(n["boundaries"][:-1]):
            ready = (b["map"] is not None and b["tail_intact"]) if interface_only else b["exact"]
            if ready:
                admitted |= 1 << j
            unsafe |= bool(b["active_tail_pairs"]) and not bool(admitted & (1 << j))
        return admitted, unsafe

    @lru_cache(None)
    def paths(node_id, admitted=0, unsafe=False, interface_only=False):
        n = nodes[node_id]
        admitted, unsafe = update(n, admitted, unsafe, interface_only)
        if n["terminal"]:
            return Counter({(admitted, unsafe, n["terminal_ready"], n["depth"]): 1})
        out = Counter()
        for e in n["edges"]:
            out.update(paths(e["to"], admitted, unsafe, interface_only))
        return out

    classes = []
    for label, count in sorted(paths(0).items()):
        admitted, unsafe, ready, depth = label
        classification = {"admitted_mask": admitted, "unsafe": unsafe,
                          "terminal_ready": ready, "events": depth, "paths": count}
        classes.append(classification)
        node_id, admitted, unsafe, edges = 0, 0, False, []
        while not nodes[node_id]["terminal"]:
            n = nodes[node_id]
            admitted, unsafe = update(n, admitted, unsafe)
            j, e = next((j, e) for j, e in enumerate(n["edges"])
                        if paths(e["to"], admitted, unsafe).get(label, 0))
            edges.append(j)
            node_id = e["to"]
        trace = lift_trace(initial, states, graph, edges)
        result["witnesses"].append({"classification": classification, "edge_indices": edges,
                                    "trace": replay(initial, roles, trace)})

    # Breadth-first search over admission history, without suppressing edges.
    pending, seen = deque([(0, 0, [])]), set()
    while pending:
        node_id, admitted, edges = pending.popleft()
        n = nodes[node_id]
        admitted, unsafe = update(n, admitted, False)
        if (node_id, admitted) in seen:
            continue
        seen.add((node_id, admitted))
        if unsafe:
            trace = lift_trace(initial, states, graph, edges)
            result["shortest_counterexample"] = {"edge_indices": edges,
                                                  "trace": replay(initial, roles, trace)}
            break
        pending.extend((e["to"], admitted, edges + [j]) for j, e in enumerate(n["edges"]))

    result["entry_counterexamples"] = {}
    for name in ("core", "gate_root"):
        entry = roles["entries"][1][name][0] if packet_count > 1 else None
        node = next((n for n in nodes if n["boundaries"][0]["map"] is None and
                     any(entry in p for p in n["boundaries"][0]["active_tail_pairs"])), None)
        if node is None:
            continue
        trace, cursor = [], node
        while cursor["parent"] is not None:
            trace.append(cursor["parent"]["pair"])
            cursor = nodes[cursor["parent"]["from"]]
        result["entry_counterexamples"][name] = replay(initial, roles, list(reversed(trace)))

    relaxed = paths(0, interface_only=True)
    summary.update({"terminal_classes": classes, "maximal_paths": sum(paths(0).values()),
                    "unsafe_paths": sum(c["paths"] for c in classes if c["unsafe"]),
                    "safe_live_paths": sum(c["paths"] for c in classes if not c["unsafe"]
                        and c["terminal_ready"] and c["admitted_mask"] == (1 << (packet_count - 1)) - 1),
                    "terminal_states": sum(n["terminal"] for n in nodes),
                    "renewal_states": [sum(n["boundaries"][i]["exact"] for n in nodes)
                                       for i in range(packet_count)],
                    "all_maximal_paths_terminal_ready": all(c["terminal_ready"] for c in classes),
                    "history_entries": paths.cache_info().currsize,
                    "interface_only_sensitivity": {
                        "definition": "Exact five-gamma labelled interface and intact input tail; detached leftover material is permitted. This is a diagnostic, not a change to the primary boundary.",
                        "unsafe_paths": sum(v for (_, unsafe, _, _), v in relaxed.items() if unsafe),
                        "safe_paths": sum(v for (_, unsafe, _, _), v in relaxed.items() if not unsafe)}})
    return result


if __name__ == "__main__":
    import json
    from pathlib import Path
    result = audit()
    root = Path(__file__).resolve().parent
    graph = result.pop("graph")
    (root / "g213_graph.json").write_text(json.dumps(graph, sort_keys=True, separators=(",", ":")) + "\n")
    (root / "g213_evidence.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps(result["summary"], indent=2))
