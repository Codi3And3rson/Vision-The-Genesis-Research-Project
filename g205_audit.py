"""Independent G-205 topology reconstruction, certificate replay and accounting.

The auditor does not call prepare, execute, observe, baseline or contract from
the experiment. It shares the immutable kernel and exact labelled graph code.
"""
from collections import Counter
import hashlib
import json

from genesis_kernel import ARITY, Universe
from g204_research import extract
from g203_research import local
from g205_research import ROOT, endpoint
from g205_controls import audit_controls
from g205_routing import audit_routing

KERNEL_SHA256 = "67ae1afcbac32ca8d6422c95c331dfda5bba367cda8d6d4cfd2b85b9cec1ace2"
SPEC_LIMITS = {"steps": 256, "population": 160}
SPEC_POLICIES = ["batch", "reverse", "min", "max"]
SPEC_KINDS = ["epsilon", "gamma", "delta"]


def _closed(u):
    u.validate()
    assert len(u.wires) == sum(ARITY[s] + 1 for s in u.agents.values())


def _observations(u, labels):
    names = {agent: label for label, agent, port in labels}
    assert len(names) == len(labels)
    assert len({label for label, _, _ in labels}) == len(labels)
    result = {}
    for label, agent, port in labels:
        assert port == 1 and u.agents[agent] == "gamma"
        assert u.wires[agent, 0] == (agent, 2)
        other, other_port = u.wires[agent, port]
        result[label] = (["label", names[other]] if other in names else
                         ["agent", u.agents[other], other_port])
    return result


def _source_module(row):
    source = Universe.from_state(row["source"])
    assert repr(local(source, row["root"], 2)) == row["motif"]
    u, mapping, boundary = extract(source, row["root"])
    p = row["passive"][0]
    assert p["initial"] == u.state()
    assert p["anchors"] == [b["anchor"] for b in boundary]
    assert p["boundary"] == boundary
    # Verify the baseline used for comparative contracts, not just its bytes.
    v = Universe.from_state(u.state())
    for pair in p["trace"]:
        v.rewrite(*pair)
        _closed(v)
    assert v.state() == p["final"] and not v.active_pairs()
    return u, p["anchors"], v


def _prepared(base, anchors, input_label, kind, consumer_label=None):
    """Build a fresh edge set; independently reconstruct all preparation edits."""
    assert 0 <= input_label < len(anchors)
    assert kind in SPEC_KINDS + ["passive"]
    assert consumer_label is None or (0 <= consumer_label < len(anchors) and consumer_label != input_label)
    stimulus = anchors[input_label]
    consumer = None if consumer_label is None else anchors[consumer_label]
    replacements = {}
    if kind != "passive":
        replacements[stimulus] = kind
    if consumer is not None:
        replacements[consumer] = "epsilon"
    state = base.state()
    state["agents"] = [[a, replacements.get(a, species)] for a, species in state["agents"]]
    wires = []
    for p, q in state["wires"]:
        if p[0] == q[0] and p[0] in replacements:
            assert {p[1], q[1]} == {0, 2}
            continue
        wires.append([[p[0], 0] if p[0] in replacements else p,
                      [q[0], 0] if q[0] in replacements else q])
    state["wires"] = wires
    u = Universe.from_state(state)
    labels = [[f"b{i}", a, 1] for i, a in enumerate(anchors)
              if i not in (input_label, consumer_label)]
    if kind == "passive":
        labels.append(["inactive_input", stimulus, 1])
    elif kind in ("gamma", "delta"):
        for port in (1, 2):
            cap = u.new_agent("gamma")
            u.connect((cap, 0), (cap, 2))
            u.connect((stimulus, port), (cap, 1))
            labels.append([f"input_aux{port}", cap, 1])
    _closed(u)
    metadata = {"labels": labels, "module_ids": sorted(set(base.agents) - set(anchors)),
                "stimulus": stimulus, "consumer": consumer,
                "initially_ready": any(stimulus in p for p in u.active_pairs())}
    return u.state(), metadata


def verify_run(initial, metadata, run, limits):
    """Replay every event, enforcing the declared scheduling and stopping rule."""
    assert run["initial"] == initial
    policy = run["policy"]
    assert policy in SPEC_POLICIES
    u = Universe.from_state(initial)
    _closed(u)
    position, round_index = 0, 0
    accepted = consumed = None
    peak = len(u.agents)
    rules = Counter()
    while True:
        active = u.active_pairs()
        if not active:
            expected_status = "normal" if u.agents else "extinct"
            break
        chosen = (list(reversed(active)) if policy == "reverse" else
                  active[:1] if policy == "min" else
                  active[-1:] if policy == "max" else active)
        if position + len(chosen) > limits["steps"]:
            expected_status = "step_cap"
            break
        expanding = sum(u.agents[a] != u.agents[b] and
                        u.agents[a] != "epsilon" and u.agents[b] != "epsilon"
                        for a, b in chosen)
        if len(u.agents) + 2 * expanding > limits["population"]:
            expected_status = "population_cap"
            break
        stop = position + len(chosen)
        assert round_index < len(run["rounds"]) and run["rounds"][round_index] == stop
        assert run["trace"][position:stop] == [list(pair) for pair in chosen]
        for a, b in chosen:
            if metadata["stimulus"] in (a, b):
                assert accepted is None
                accepted = position
            if metadata["consumer"] in (a, b):
                assert consumed is None
                consumed = position
            rules[u.rewrite(a, b)] += 1
            position += 1
            _closed(u)
            peak = max(peak, len(u.agents))
        round_index += 1
    assert position == len(run["trace"]) and round_index == len(run["rounds"])
    assert run["status"] == expected_status
    assert run["final"] == u.state()
    assert run["accepted_step"] == accepted and run["consumer_step"] == consumed
    assert (metadata["stimulus"] not in u.agents) == (accepted is not None)
    if metadata["consumer"] is not None:
        assert (metadata["consumer"] not in u.agents) == (consumed is not None)
    assert run["peak"] == peak and run["rules"] == dict(rules)
    assert run["observation"] == _observations(u, metadata["labels"])
    assert run["endpoint"] == endpoint(u, metadata["labels"])
    assert run["module_survivors"] == sorted(set(metadata["module_ids"]) & set(u.agents))
    return u


def _runs(initial, metadata, runs, limits, counts):
    assert [run["policy"] for run in runs] == SPEC_POLICIES
    for run in runs:
        verify_run(initial, metadata, run, limits)
        counts["replayed_runs"] += 1
        counts["replayed_steps"] += len(run["trace"])
    if all(run["status"] in ("normal", "extinct") for run in runs):
        assert all(run["endpoint"] == runs[0]["endpoint"] for run in runs[1:])
        counts["schedule_agreement_cases"] += 1


def audit(evidence=None, write=True):
    z = json.loads((ROOT / "g205_evidence.json").read_text(encoding="utf-8")) if evidence is None else evidence
    assert z["schema"] == "genesis-g205-v1"
    assert z["limits"] == SPEC_LIMITS and z["policies"] == SPEC_POLICIES and z["kinds"] == SPEC_KINDS
    assert hashlib.sha256((ROOT / "genesis_kernel.py").read_bytes()).hexdigest() == KERNEL_SHA256
    assert z["kernel_sha256"] == KERNEL_SHA256
    source_bytes = (ROOT / "g204_evidence.json").read_bytes()
    assert z["source_sha256"] == hashlib.sha256(source_bytes).hexdigest()
    rows = json.loads(source_bytes)["rows"]
    modules = [_source_module(row) for row in rows]
    expected = [(i, label, kind) for i, (_, anchors, _) in enumerate(modules)
                for label in range(len(anchors)) for kind in SPEC_KINDS]
    assert [(t["row"], t["input"], t["kind"]) for t in z["trials"]] == expected
    counts = Counter()
    by_kind = {kind: Counter() for kind in SPEC_KINDS}
    motif_endpoints = {}
    expected_consumers = []
    for trial in z["trials"]:
        i, label, kind = trial["row"], trial["input"], trial["kind"]
        base, anchors, baseline = modules[i]
        initial, metadata = _prepared(base, anchors, label, kind)
        assert trial["meta"] == metadata
        _runs(initial, metadata, trial["runs"], z["limits"], counts)
        run = trial["runs"][0]
        before = _observations(baseline, [[f"b{j}", a, 1] for j, a in enumerate(anchors) if j != label])
        after = run["observation"]
        changed = sorted(name for name, value in before.items() if after[name] != value)
        pairs = sorted([name, value[1]] for name, value in after.items()
                       if value[0] == "label" and name < value[1])
        contract = {"input_consumed": run["accepted_step"] is not None,
                    "changed_spectators": changed, "label_pairs": pairs,
                    "quiescent": run["status"] in ("normal", "extinct")}
        assert trial["contract"] == contract
        c = by_kind[kind]
        c["trials"] += 1
        c["initially_ready"] += metadata["initially_ready"]
        c["inputs_consumed"] += contract["input_consumed"]
        c["dormant_inputs"] += not contract["input_consumed"]
        c["changed_spectator_cases"] += bool(changed)
        c["changed_spectators"] += len(changed)
        c["label_pair_cases"] += bool(pairs)
        c["label_pairs"] += len(pairs)
        c["batch_steps"] += len(run["trace"])
        c["normal"] += run["status"] == "normal"
        c["extinct"] += run["status"] == "extinct"
        c["capped"] += not contract["quiescent"]
        c["all_original_module_agents_consumed"] += not run["module_survivors"]
        c["peak_agents"] = max(c["peak_agents"], run["peak"])
        for record in trial["runs"]:
            if record["status"] not in ("normal", "extinct"):
                continue
            key = (rows[i]["motif"], label, kind, record["policy"])
            if key in motif_endpoints:
                assert motif_endpoints[key] == record["endpoint"]
                counts["same_motif_endpoint_comparisons"] += 1
            else:
                motif_endpoints[key] = record["endpoint"]
        if kind == "epsilon":
            expected_consumers.extend((i, label, int(output[1:])) for output in changed)
    assert [(c["row"], c["input"], c["output"]) for c in z["consumers"]] == expected_consumers
    consumer_counts = Counter()
    for case in z["consumers"]:
        base, anchors, _ = modules[case["row"]]
        assert set(case["cases"]) == {"epsilon", "passive"}
        for kind in ("epsilon", "passive"):
            initial, metadata = _prepared(base, anchors, case["input"], kind, case["output"])
            record = case["cases"][kind]
            assert record["meta"] == metadata
            _runs(initial, metadata, record["runs"], z["limits"], counts)
        on, off = (case["cases"][kind]["runs"][0] for kind in ("epsilon", "passive"))
        on_meta = case["cases"]["epsilon"]["meta"]
        initial_on = Universe.from_state(on["initial"])
        initially_active = any(on_meta["consumer"] in p for p in initial_on.active_pairs())
        input_required = (on["consumer_step"] is not None and off["consumer_step"] is None)
        for on_run, off_run in zip(case["cases"]["epsilon"]["runs"], case["cases"]["passive"]["runs"]):
            policy_required = (on_run["consumer_step"] is not None and off_run["consumer_step"] is None)
            assert policy_required == input_required
            if policy_required:
                assert on_run["accepted_step"] is not None and on_run["accepted_step"] < on_run["consumer_step"]
                assert not initially_active
            consumer_counts["input_required_policy_checks"] += policy_required
        consumer_counts["comparisons"] += 1
        consumer_counts["on_consumed"] += on["consumer_step"] is not None
        consumer_counts["off_consumed"] += off["consumer_step"] is not None
        consumer_counts["initially_active"] += initially_active
        consumer_counts["input_required"] += input_required
        consumer_counts["on_batch_steps"] += len(on["trace"])
        consumer_counts["off_batch_steps"] += len(off["trace"])
    control_counts = audit_controls(z["controls"])
    routing_counts = audit_routing(z["routing"], z["trials"], rows)
    counts["occurrences"] = len(rows)
    counts["motifs"] = len({row["motif"] for row in rows})
    counts["boundary_labels"] = sum(len(anchors) for _, anchors, _ in modules)
    counts["single_port_trials"] = len(z["trials"])
    counts["inherited_baseline_steps"] = sum(len(row["passive"][0]["trace"]) for row in rows)
    counts["controls_steps"] = control_counts["steps"]
    counts["routing_runs"] = routing_counts["runs"]
    counts["routing_steps"] = routing_counts["steps"]
    counts["total_replayed_steps"] = (counts["replayed_steps"] + control_counts["steps"]
                                      + counts["inherited_baseline_steps"] + routing_counts["steps"])
    result = {"schema": "genesis-g205-audit-v1", "stats": dict(counts),
              "by_kind": {kind: dict(value) for kind, value in by_kind.items()},
              "consumers": dict(consumer_counts), "controls": control_counts,
              "routing": routing_counts}
    if write:
        (ROOT / "g205_audit.json").write_bytes((json.dumps(result, separators=(",", ":"), sort_keys=True) + "\n").encode("utf-8"))
    return result


if __name__ == "__main__":
    print(json.dumps(audit(), indent=2))
