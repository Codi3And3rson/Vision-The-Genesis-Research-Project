"""Finite two-input controls for G-206; no runtime graph editing.

One initially connected two-cell module consumes two prepared inputs in order.
The first response opens a native gamma-gamma gate. The gate releases the
original second input into the residual cell. This consumes a finite stock of
two distinct module cells; it is deliberately not a restoration witness.
"""
from collections import Counter

from genesis_kernel import ARITY, Universe

SCHEMA = "genesis-g206-two-input-controls-v1"
POLICIES = ("batch", "reverse", "min", "max")


def _closed(u):
    u.validate()
    assert len(u.wires) == sum(ARITY[s] + 1 for s in u.agents.values())


def _anchor(u):
    a = u.new_agent("gamma")
    u.connect((a, 0), (a, 2))
    return a


def build_control(first_on=True, second_on=True):
    if type(first_on) is not bool or type(second_on) is not bool:
        raise ValueError("Control switches must be bool")
    u = Universe(capacity=32, fuel=64)
    m1, m2 = u.new_agent("gamma"), u.new_agent("delta")
    first = u.new_agent("gamma")
    gate_a, gate_b = u.new_agent("gamma"), u.new_agent("gamma")
    second = u.new_agent("epsilon") if second_on else _anchor(u)
    reference, output, ack_a, ack_b = [_anchor(u) for _ in range(4)]
    blockers = []
    if first_on:
        u.connect((m1, 0), (first, 0))
    else:
        blockers = [_anchor(u), _anchor(u)]
        u.connect((m1, 0), (blockers[0], 1))
        u.connect((first, 0), (blockers[1], 1))
    # M1 and M2 are connected before execution. First input annihilation
    # leaves the single residual M2, with its auxiliary 2 at reference.
    for p, q in [((m1, 1), (m2, 2)), ((m1, 2), (gate_b, 0)),
                 ((first, 1), (gate_a, 0)), ((first, 2), (reference, 1)),
                 ((gate_a, 1), (second, 0 if second_on else 1)),
                 ((gate_a, 2), (ack_a, 1)), ((gate_b, 1), (ack_b, 1)),
                 ((gate_b, 2), (m2, 0)), ((m2, 1), (output, 1))]:
        u.connect(p, q)
    _closed(u)
    labels = {"module_cells": [m1, m2], "first_input": first,
              "second_input": second, "gate": [gate_a, gate_b],
              "reference_anchor": reference, "output_anchor": output,
              "ack_anchors": [ack_a, ack_b], "blockers": blockers}
    return u, labels


def _outcome(u, labels, first_step, gate_step, second_step):
    m1, m2 = labels["module_cells"]
    a, b = labels["ack_anchors"]
    observed = {}
    for name in ("reference_anchor", "output_anchor"):
        agent, port = u.wires[(labels[name], 1)]
        observed[name] = [u.agents[agent], port]
    return {"first_step": first_step, "gate_step": gate_step,
            "second_step": second_step,
            "second_input_processed": second_step is not None,
            "first_acknowledged": u.wires[(a, 1)] == (b, 1),
            "outputs": observed,
            "remaining_original_cells": [x for x in (m1, m2) if x in u.agents],
            "normal_form": not u.active_pairs(),
            "same_cell_processed_twice": False,
            "module_restored": False,
            "prepared_module_cells": 2,
            "finite_cell_consumption": 2 - sum(x in u.agents for x in (m1, m2))}


def _execute(initial, labels, policy):
    u = Universe.from_state(initial)
    trace, ends, events = [], [], []
    first_step = gate_step = second_step = None
    while u.active_pairs():
        pairs = u.active_pairs()
        if policy == "reverse":
            pairs.reverse()
        elif policy == "min":
            pairs = pairs[:1]
        elif policy == "max":
            pairs = pairs[-1:]
        assert len(trace) + len(pairs) <= 8
        for pair in pairs:
            index = len(trace)
            old = set(u.agents)
            if labels["first_input"] in pair:
                first_step = index
            if set(pair) == set(labels["gate"]):
                gate_step = index
            if labels["second_input"] in pair:
                second_step = index
            rule = u.rewrite(*pair)
            trace.append(list(pair))
            events.append({"pair": list(pair), "rule": rule,
                           "born": sorted(set(u.agents) - old)})
            _closed(u)
        ends.append(len(trace))
    return {"policy": policy, "trace": trace, "rounds": ends,
            "events": events, "final": u.state(),
            "outcome": _outcome(u, labels, first_step, gate_step, second_step)}


def control_certificate(first_on=True, second_on=True):
    u, labels = build_control(first_on, second_on)
    initial = u.state()
    return {"first_on": first_on, "second_on": second_on,
            "initial": initial, "labels": labels,
            "runs": [_execute(initial, labels, p) for p in POLICIES]}


def verify_control(cert):
    """Independent labelled topology and native event-order validation."""
    first_on, second_on = cert["first_on"], cert["second_on"]
    assert type(first_on) is bool and type(second_on) is bool
    labels = cert["labels"]
    m1, m2 = labels["module_cells"]
    first, second = labels["first_input"], labels["second_input"]
    ga, gb = labels["gate"]
    ref, output = labels["reference_anchor"], labels["output_anchor"]
    ack_a, ack_b = labels["ack_anchors"]
    blockers = labels["blockers"]
    assert len(blockers) == (0 if first_on else 2)
    all_ids = [m1, m2, first, second, ga, gb, ref, output, ack_a, ack_b] + blockers
    assert len(set(all_ids)) == len(all_ids)
    source = Universe.from_state(cert["initial"])
    _closed(source)
    assert source.tick == 0 and source.capacity == 32 and source.fuel == 64
    expected_species = {a: "gamma" for a in all_ids}
    expected_species[m2] = "delta"
    expected_species[second] = "epsilon" if second_on else "gamma"
    assert source.agents == expected_species
    edges = {}

    def edge(p, q):
        assert p not in edges and q not in edges
        edges[p], edges[q] = q, p

    for a in [ref, output, ack_a, ack_b] + blockers + ([] if second_on else [second]):
        edge((a, 0), (a, 2))
    if first_on:
        edge((first, 0), (m1, 0))
    else:
        edge((m1, 0), (blockers[0], 1))
        edge((first, 0), (blockers[1], 1))
    edge((m1, 1), (m2, 2))
    edge((m1, 2), (gb, 0))
    edge((first, 1), (ga, 0))
    edge((first, 2), (ref, 1))
    edge((ga, 1), (second, 0 if second_on else 1))
    edge((ga, 2), (ack_a, 1))
    edge((gb, 1), (ack_b, 1))
    edge((gb, 2), (m2, 0))
    edge((m2, 1), (output, 1))
    assert source.wires == edges
    assert all(second not in pair for pair in source.active_pairs())
    assert [run["policy"] for run in cert["runs"]] == list(POLICIES)
    steps = 3 if first_on and second_on else 2 if first_on else 0
    counts = Counter({"cases": 1, "runs": 4, "steps": 4 * steps,
                      "second_input_positive_cases": int(first_on and second_on),
                      "inactive_first_cases": int(not first_on),
                      "inactive_second_cases": int(first_on and not second_on)})
    expected_pairs = [sorted((m1, first)), sorted((ga, gb))]
    if second_on:
        expected_pairs.append(sorted((m2, second)))
    for run in cert["runs"]:
        u = Universe.from_state(cert["initial"])
        assert len(run["trace"]) == len(run["events"]) == steps
        assert run["rounds"] == list(range(1, steps + 1))
        assert run["trace"] == (expected_pairs if first_on else [])
        for index, pair in enumerate(run["trace"]):
            assert u.active_pairs() == [tuple(pair)]
            before = set(u.agents)
            result = u.rewrite(*pair)
            assert run["events"][index] == {"pair": pair, "rule": result,
                                             "born": sorted(set(u.agents) - before)}
            _closed(u)
            if index == 0:
                assert m1 not in u.agents and m2 in u.agents
                assert u.wires[(ga, 0)] == (gb, 0)
                assert u.wires[(m2, 2)] == (ref, 1)
                assert second in u.agents and all(second not in p for p in u.active_pairs())
            elif index == 1:
                assert u.wires[(second, 0 if second_on else 1)] == (m2, 0)
                assert u.wires[(ack_a, 1)] == (ack_b, 1)
                assert m2 in u.agents and second in u.agents
            elif index == 2:
                assert m2 not in u.agents and second not in u.agents
                newborn = set(u.agents) - before
                assert len(newborn) == 2
                assert all(u.agents[a] == "epsilon" for a in newborn)
                assert {u.wires[(a, 0)] for a in newborn} == {(ref, 1), (output, 1)}
        assert u.state() == run["final"] and not u.active_pairs()
        observations = {}
        for name, anchor in (("reference_anchor", ref), ("output_anchor", output)):
            other, port = u.wires[(anchor, 1)]
            observations[name] = [u.agents[other], port]
        expected_outcome = {"first_step": 0 if first_on else None,
                            "gate_step": 1 if first_on else None,
                            "second_step": 2 if first_on and second_on else None,
                            "second_input_processed": first_on and second_on,
                            "first_acknowledged": first_on,
                            "outputs": observations,
                            "remaining_original_cells": [] if first_on and second_on else [m2] if first_on else [m1, m2],
                            "normal_form": True, "same_cell_processed_twice": False,
                            "module_restored": False, "prepared_module_cells": 2,
                            "finite_cell_consumption": 2 if first_on and second_on else 1 if first_on else 0}
        assert run["outcome"] == expected_outcome
        if first_on and second_on:
            assert observations == {"reference_anchor": ["epsilon", 0], "output_anchor": ["epsilon", 0]}
    assert all(run["final"] == cert["runs"][0]["final"] for run in cert["runs"])
    return dict(counts)


def run_controls():
    cases = [control_certificate(first, second) for first in (True, False) for second in (True, False)]
    stats = Counter()
    for case in cases:
        stats.update(verify_control(case))
    return {"schema": SCHEMA, "cases": cases, "summary": dict(stats)}


def audit_controls(data):
    assert data["schema"] == SCHEMA
    assert [(c["first_on"], c["second_on"]) for c in data["cases"]] == [
        (first, second) for first in (True, False) for second in (True, False)]
    stats = Counter()
    for case in data["cases"]:
        stats.update(verify_control(case))
    assert data["summary"] == dict(stats)
    return dict(stats)


if __name__ == "__main__":
    import json
    print(json.dumps(run_controls()["summary"], indent=2))
