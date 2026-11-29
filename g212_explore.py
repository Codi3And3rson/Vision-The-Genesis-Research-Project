"""Focused exhaustive safety/liveness graphs for six uniform R-port variants.

Only initialization changes. Every outgoing edge is an unfiltered native
interaction; the admission latch is observational and never schedules a pair.
"""
from collections import Counter, deque
from copy import deepcopy
from functools import lru_cache
from itertools import permutations

from genesis_kernel import Universe, digest
from g207_interface import make_template, match_interface
from g209_probe import closed, native_event
from g211_copy_probe import build as inherited_build


def build_variant(permutation=(0, 1, 2)):
    permutation = tuple(permutation)
    assert sorted(permutation) == [0, 1, 2]
    source, old_roles = inherited_build()
    roles = deepcopy(old_roles)
    rs = {packet[3] for packet in roles["packets"]}

    def port(p):
        a, i = p
        return (a, permutation[i] if a in rs else i)

    # Relabel ports in a prepared state, never in a live run.
    state = source.state()
    state["wires"] = [[list(port(p)), list(port(q))] for p, q in state["wires"]]
    u = Universe.from_state(state)
    roles["entries"] = [{name: port(p) for name, p in row.items()} for row in roles["entries"]]
    roles["exits"] = [{name: port(p) for name, p in row.items()} for row in roles["exits"]]
    codes = []
    for i, packet in enumerate(roles["packets"]):
        local = {a: j for j, a in enumerate(packet)}
        slots = {"in_" + name: p for name, p in roles["entries"][i].items()}
        slots.update({"out_" + name: p for name, p in roles["exits"][i].items()})
        template = make_template(u, packet, slots)
        codes.append({"species": [u.agents[a] for a in packet],
                      "internal_wires": sorted(sorted([[local[a], p], [local[b], q]])
                                               for (a, p), (b, q) in template["internal_wires"]),
                      "slots": {name: [local[a], p] for name, (a, p) in template["slots"].items()}})
    assert codes[0] == codes[1]
    roles["packet_codes"] = codes
    future = set(roles["packets"][1])
    roles["future_internal_wires"] = [[list(p), list(q)] for p, q in u.wires.items()
                                       if p < q and p[0] in future and q[0] in future]
    roles["permutation"] = list(permutation)
    closed(u)
    return u, roles


def observe(u, roles, original):
    packets = {a for packet in roles["packets"] for a in packet}
    future = set(roles["packets"][1])
    anchors = set(roles["anchors"].values())
    context = packets | anchors
    first_map = match_interface(roles["module_template"], u, roles["entries"][1], context)
    intact = all(u.agents.get(a) == "delta" for a in future) and all(
        u.wires.get(tuple(p)) == tuple(q) for p, q in roles["future_internal_wires"])
    first_ready = (first_map is not None and intact and not (set(first_map.values()) & original)
                   and set(u.agents) == set(first_map.values()) | future | anchors)
    tail_map = match_interface(roles["module_template"], u,
                               {name: (a, 1) for name, a in roles["anchors"].items()}, context)
    terminal_ready = (tail_map is not None and not (set(tail_map.values()) & original)
                      and set(u.agents) == set(tail_map.values()) | anchors)
    active = u.active_pairs()
    return {"first_ready": first_ready, "first_map": first_map,
            "future_active_pairs": [list(pair) for pair in active if set(pair) & future],
            "terminal_ready": terminal_ready, "terminal_map": tail_map,
            "packets_consumed": not (packets & set(u.agents)), "terminal": not active}


def graph_key(u):
    return (tuple(sorted(u.agents.items())),
            tuple((p, q) for p, q in sorted(u.wires.items()) if p < q), u.next_id)


def replay(initial, roles, trace):
    u = Universe.from_state(initial)
    original = set(u.agents)
    seen_ready = unsafe = False
    events, checkpoints = [], []
    for index in range(len(trace) + 1):
        o = observe(u, roles, original)
        seen_ready = seen_ready or o["first_ready"]
        unsafe = unsafe or (bool(o["future_active_pairs"]) and not seen_ready)
        checkpoints.append({"after": index, **o, "admitted": seen_ready, "unsafe_history": unsafe})
        if index < len(trace):
            events.append(native_event(u, trace[index]))
    return {"events": events, "checkpoints": checkpoints, "final": u.state(),
            "ledger": {"initial_agents": len(initial["agents"]),
                       "births": sum(len(e["born"]) for e in events),
                       "consumptions": sum(len(e["consumed"]) for e in events),
                       "final_agents": len(u.agents)}}


def audit(permutation=(0, 1, 2), max_states=50000, max_events=40):
    start, roles = build_variant(permutation)
    initial, original = start.state(), set(start.agents)
    states = [start]
    ids = {graph_key(start): 0}
    nodes, reasons = [], []
    index = 0
    max_population = len(start.agents)
    while index < len(states):
        u = states[index]
        o = observe(u, roles, original)
        node = {"id": index, "depth": u.tick, "digest": digest(u.state()), **o, "edges": []}
        nodes.append(node)
        pairs = u.active_pairs()
        if pairs and u.tick >= max_events:
            reasons.append({"node": index, "reason": "event_bound"})
            break
        for pair in pairs:
            child = Universe.from_state(u.state())
            try:
                native_event(child, pair)
            except RuntimeError as error:
                reasons.append({"node": index, "reason": "kernel_resource_bound", "detail": str(error)})
                break
            max_population = max(max_population, len(child.agents))
            key = graph_key(child)
            if key not in ids:
                if len(states) >= max_states:
                    reasons.append({"node": index, "reason": "state_bound"})
                    break
                ids[key] = len(states)
                states.append(child)
            target = ids[key]
            # For this binary-only graph, next_id and population fix the event
            # count. This also checks that the observed finite graph is a DAG.
            assert states[target].tick == u.tick + 1
            node["edges"].append({"pair": list(pair), "to": target})
        if reasons:
            break
        index += 1
    complete = not reasons and len(nodes) == len(states)
    graph = {"initial": initial, "roles": roles, "complete": complete,
             "history_rule": "On arrival, admitted |= first_ready; unsafe |= bool(future_active_pairs) and not admitted. Once admitted, later packet activity is legitimate even while the module changes.",
             "nodes": nodes, "unexpanded_states": {str(i): states[i].state() for i in range(len(nodes), len(states))}}
    summary = {"permutation": list(permutation), "entry_port": permutation[0],
               "service_port": permutation[1], "continuation_port": permutation[2],
               "complete": complete, "bounds": {"states": max_states, "events": max_events},
               "cutoffs": reasons, "states_discovered": len(states), "states_expanded": len(nodes),
               "edges": sum(len(n["edges"]) for n in nodes), "max_population": max_population,
               "max_depth": max(s.tick for s in states)}
    result = {"summary": summary, "graph": graph, "terminal_witnesses": [], "shortest_premature_prefix": None}
    if not complete:
        summary.update({"safety": "unresolved", "liveness": "unresolved"})
        return result

    @lru_cache(None)
    def paths(node_id, admitted=False, unsafe=False):
        n = nodes[node_id]
        admitted = admitted or n["first_ready"]
        unsafe = unsafe or (bool(n["future_active_pairs"]) and not admitted)
        if n["terminal"]:
            return Counter({(admitted, unsafe, n["terminal_ready"], n["packets_consumed"], n["depth"]): 1})
        out = Counter()
        for edge in n["edges"]:
            out.update(paths(edge["to"], admitted, unsafe))
        return out

    counts = paths(0)
    classes = []
    for label, count in sorted(counts.items()):
        admitted, unsafe, terminal_ready, consumed, depth = label
        classes.append({"first_renewal_seen": admitted, "unsafe_history": unsafe,
                        "terminal_module_ready": terminal_ready, "packets_consumed": consumed,
                        "events": depth, "paths": count})
        node_id, seen, bad, trace = 0, False, False, []
        while not nodes[node_id]["terminal"]:
            n = nodes[node_id]
            seen = seen or n["first_ready"]
            bad = bad or (bool(n["future_active_pairs"]) and not seen)
            edge = next(e for e in n["edges"] if paths(e["to"], seen, bad).get(label, 0))
            trace.append(edge["pair"])
            node_id = edge["to"]
        result["terminal_witnesses"].append({"classification": classes[-1], "trace": replay(initial, roles, trace)})

    # BFS of graph plus admission history gives an actual shortest safety prefix.
    pending = deque([(0, False, [])])
    visited = set()
    while pending:
        node_id, admitted, trace = pending.popleft()
        n = nodes[node_id]
        admitted = admitted or n["first_ready"]
        if (node_id, admitted) in visited:
            continue
        visited.add((node_id, admitted))
        if n["future_active_pairs"] and not admitted:
            result["shortest_premature_prefix"] = replay(initial, roles, trace)
            break
        pending.extend((e["to"], admitted, trace + [e["pair"]]) for e in n["edges"])
    unsafe_count = sum(count for (admitted, unsafe, good, consumed, depth), count in counts.items() if unsafe)
    strict_count = sum(count for (admitted, unsafe, good, consumed, depth), count in counts.items()
                       if admitted and not unsafe and good and consumed)
    summary.update({"terminal_classes": classes, "maximal_paths": sum(counts.values()),
                    "unsafe_maximal_paths": unsafe_count, "strict_safe_live_paths": strict_count,
                    "terminal_graph_states": sum(n["terminal"] for n in nodes),
                    "first_ready_graph_states": sum(n["first_ready"] for n in nodes),
                    "history_memo_entries": paths.cache_info().currsize,
                    "all_maximal_paths_terminal_module_ready": all(label[2] and label[3] for label in counts),
                    "renewal_then_subsequent_processing_possible": any(label[0] and label[2] and label[3] for label in counts),
                    "safety": "falsified" if unsafe_count else "proved_for_complete_finite_graph",
                    "liveness": "proved_for_all_maximal_paths" if all(label[0] and label[2] and label[3] for label in counts)
                        else "existential_only" if any(label[0] and label[2] and label[3] for label in counts) else "failed",
                    "cycles": 0})
    return result


def run_all():
    return [audit(p) for p in permutations((0, 1, 2))]
