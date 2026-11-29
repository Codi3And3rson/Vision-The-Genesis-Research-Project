"""Finite native relay controls for G-205, separate from sampled motifs.

An epsilon input erases one prepared gamma/delta relay, producing epsilon
at each auxiliary interface. One output is already wired to the next relay.
The last output drives a native consumer. These are finite one-shot programs:
the relays are consumed, and no ready relay is restored in these examples.
"""

from collections import Counter

from genesis_kernel import ARITY, Universe


SCHEMA = "genesis-g205-finite-cascade-v1"


def _closed(u):
    u.validate()
    assert len(u.wires) == sum(ARITY[s] + 1 for s in u.agents.values())


def _anchor(u, endpoint):
    a = u.new_agent("gamma")
    u.connect((a, 0), (a, 2))
    u.connect(endpoint, (a, 1))
    return a


def build_control(depth, active=True):
    """Prepare a closed cascade before its first rewrite; return graph/labels."""
    if type(depth) is not int or not 1 <= depth <= 32:
        raise ValueError("depth must be an integer in [1, 32]")
    if type(active) is not bool:
        raise ValueError("active must be bool")
    u = Universe(capacity=256, fuel=1000)
    relays = [u.new_agent("gamma" if i % 2 == 0 else "delta")
              for i in range(depth)]
    consumer = u.new_agent("delta")
    if active:
        stimulus = u.new_agent("epsilon")
        u.connect((stimulus, 0), (relays[0], 0))
        stimulus_port = 0
    else:
        stimulus = _anchor(u, (relays[0], 0))
        stimulus_port = 1
    anchors = []
    for i, a in enumerate(relays):
        downstream = relays[i + 1] if i + 1 < depth else consumer
        u.connect((a, 1), (downstream, 0))
        anchors.append(_anchor(u, (a, 2)))
    terminals = [_anchor(u, (consumer, p)) for p in (1, 2)]
    labels = {
        "relays": relays,
        "consumer": consumer,
        "stimulus": stimulus,
        "stimulus_port": stimulus_port,
        "waste_anchors": anchors,
        "terminal_anchors": terminals,
        "interface_contract": {
            "input": "epsilon at principal port 0",
            "output": "new epsilon at auxiliary port 1",
            "waste": "new epsilon at auxiliary port 2",
        },
    }
    _closed(u)
    return u, labels


def control_certificate(depth, active=True):
    u, labels = build_control(depth, active)
    initial = u.state()
    targets = labels["relays"] + [labels["consumer"]]
    origins = {}
    trace, events = [], []
    while u.active_pairs():
        pairs = u.active_pairs()
        assert len(pairs) == 1
        pair = pairs[0]
        target = targets[len(events)]
        assert target in pair
        token = next(a for a in pair if a != target)
        assert u.agents[token] == "epsilon"
        recipient = [u.wires[(target, p)] for p in (1, 2)]
        old_next = u.next_id
        rule = u.rewrite(*pair)
        born = list(range(old_next, u.next_id))
        step = len(events) + 1
        events.append({
            "step": step,
            "role": "relay" if target in labels["relays"] else "consumer",
            "target": target,
            "input_token": token,
            "causal_parent": origins.get(token),
            "pair": list(pair),
            "rule": rule,
            "born": born,
            "emitted": [
                {"token": a, "output_port": p, "recipient": list(q)}
                for a, p, q in zip(born, (1, 2), recipient)
            ],
        })
        origins.update((a, step) for a in born)
        trace.append(list(pair))
        _closed(u)
    outcome = {
        "normal_form": not u.active_pairs(),
        "native_consumer_fired": labels["consumer"] not in u.agents,
        "relay_events": sum(e["role"] == "relay" for e in events),
        "consumer_events": sum(e["role"] == "consumer" for e in events),
        "remaining_original_relays": [a for a in labels["relays"] if a in u.agents],
        "ready_relays_restored": False,
        "reusable_cycle_demonstrated": False,
    }
    return {
        "schema": SCHEMA, "depth": depth, "active": active,
        "labels": labels, "initial": initial, "trace": trace,
        "events": events, "final": u.state(), "outcome": outcome,
    }


def verify_control(cert):
    """Audit prepared topology, native replay and observed causal edges.

    Does not call the experiment runner or derive a certificate for comparison.
    The explicit labelled graph is validated against the stated relay contract.
    """
    assert cert["schema"] == SCHEMA
    depth, active = cert["depth"], cert["active"]
    assert type(depth) is int and 1 <= depth <= 32
    assert type(active) is bool
    labels = cert["labels"]
    relays = labels["relays"]
    consumer, stimulus = labels["consumer"], labels["stimulus"]
    waste, terminals = labels["waste_anchors"], labels["terminal_anchors"]
    assert len(relays) == len(waste) == depth and len(terminals) == 2
    all_ids = relays + [consumer, stimulus] + waste + terminals
    assert len(set(all_ids)) == len(all_ids)
    assert labels["stimulus_port"] == (0 if active else 1)
    assert labels["interface_contract"] == {
        "input": "epsilon at principal port 0",
        "output": "new epsilon at auxiliary port 1",
        "waste": "new epsilon at auxiliary port 2",
    }
    u = Universe.from_state(cert["initial"])
    _closed(u)
    assert set(u.agents) == set(all_ids)
    assert u.tick == 0 and u.fuel == 1000 and u.capacity == 256
    expected_species = {a: "gamma" if i % 2 == 0 else "delta"
                        for i, a in enumerate(relays)}
    expected_species.update({consumer: "delta", stimulus: "epsilon" if active else "gamma"})
    expected_species.update((a, "gamma") for a in waste + terminals)
    assert u.agents == expected_species
    expected_wires = {}

    def edge(p, q):
        assert p not in expected_wires and q not in expected_wires
        expected_wires[p], expected_wires[q] = q, p

    edge((stimulus, 0 if active else 1), (relays[0], 0))
    if not active:
        edge((stimulus, 0), (stimulus, 2))
    for i, a in enumerate(relays):
        edge((a, 1), (relays[i + 1] if i + 1 < depth else consumer, 0))
        edge((a, 2), (waste[i], 1))
    for p, anchor in enumerate(terminals, 1):
        edge((consumer, p), (anchor, 1))
    for anchor in waste + terminals:
        edge((anchor, 0), (anchor, 2))
    assert u.wires == expected_wires
    count = depth + 1 if active else 0
    assert len(cert["trace"]) == len(cert["events"]) == count
    prior_output = stimulus
    for index, pair in enumerate(cert["trace"]):
        assert u.active_pairs() == [tuple(pair)]
        target = (relays + [consumer])[index]
        assert set(pair) == {target, prior_output}
        event = cert["events"][index]
        assert event["step"] == index + 1
        assert event["role"] == ("relay" if index < depth else "consumer")
        assert event["target"] == target and event["input_token"] == prior_output
        assert event["causal_parent"] == (None if index == 0 else index)
        assert event["pair"] == pair
        assert u.agents[prior_output] == "epsilon"
        old_recipients = [u.wires[(target, p)] for p in (1, 2)]
        old_agents = set(u.agents)
        result = u.rewrite(*pair)
        assert event["rule"] == result
        born = sorted(set(u.agents) - old_agents)
        assert len(born) == 2 and event["born"] == born
        assert len(event["emitted"]) == 2
        for port, (token, recipient, output) in enumerate(zip(born, old_recipients, event["emitted"]), 1):
            assert output == {"token": token, "output_port": port, "recipient": list(recipient)}
            assert u.agents[token] == "epsilon" and u.wires[(token, 0)] == recipient
        prior_output = born[0]
        _closed(u)
    assert not u.active_pairs() and u.state() == cert["final"]
    assert cert["outcome"] == {
        "normal_form": True,
        "native_consumer_fired": active,
        "relay_events": depth if active else 0,
        "consumer_events": 1 if active else 0,
        "remaining_original_relays": [] if active else relays,
        "ready_relays_restored": False,
        "reusable_cycle_demonstrated": False,
    }
    # Passive anchors are permanent; active runs leave only these and epsilon.
    assert all(a in u.agents and u.wires[(a, 0)] == (a, 2) for a in waste + terminals)
    if active:
        assert not (set(relays + [consumer, stimulus]) & set(u.agents))
        assert all(s == "epsilon" for a, s in u.agents.items() if a not in waste + terminals)
    return {"cases": 1, "steps": count, "causal_edges": max(0, count - 1),
            "relay_events": depth if active else 0, "consumer_events": int(active),
            "passive_controls": int(not active)}


def audit_controls(data):
    assert data["schema"] == SCHEMA
    assert [(c["depth"], c["active"]) for c in data["cases"]] == [
        (d, a) for d in (1, 2, 4) for a in (True, False)]
    counts = Counter()
    for cert in data["cases"]:
        counts.update(verify_control(cert))
    assert data["summary"] == dict(counts)
    return dict(counts)


def run_controls():
    cases = [control_certificate(d, a) for d in (1, 2, 4) for a in (True, False)]
    counts = Counter()
    for cert in cases:
        counts.update(verify_control(cert))
    return {"schema": SCHEMA, "cases": cases, "summary": dict(counts)}


if __name__ == "__main__":
    import json
    print(json.dumps(run_controls()["summary"], indent=2))
