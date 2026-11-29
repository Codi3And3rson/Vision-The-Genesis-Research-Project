"""Independent G-207 preparation, replay, interface-map and material audit.

The native kernel and matcher are shared. Every returned mapping is separately
checked against the complete template edge/slot specification. Preparation,
event accounting, restoration ledger and acceptance are recomputed here.
"""
from collections import Counter
import hashlib
import json

from genesis_kernel import ARITY, Universe
from g064_recurrence import canon
from g181_research import component
from g205_audit import _source_module
from g205_research import ROOT, endpoint
from g207_interface import match_interface
from g207_controls import audit_controls

PARENT_HASH = "8e2a4cc0c10cd0f36fcc40dca08732531f75e4819ab602042421197ec15f3b9e"
KERNEL_HASH = "67ae1afcbac32ca8d6422c95c331dfda5bba367cda8d6d4cfd2b85b9cec1ace2"
POLICIES = ["batch", "reverse", "min", "max"]
STAGES = ["raw", "normalized"]
KINDS = ["gamma", "delta"]
LIMITS = {"steps": 256, "population": 160}


def closed(u):
    u.validate()
    assert len(u.wires) == sum(ARITY[s] + 1 for s in u.agents.values())


def prepared(base, anchors, label, kind, arm, blocked=False):
    assert kind in KINDS and arm in (1, 2) and type(blocked) is bool
    assert 0 <= label < len(anchors)
    module = set(base.agents) - set(anchors)
    first = anchors[label]
    slots = {"input" if i == label else f"b{i}": list(base.wires[a, 1])
             for i, a in enumerate(anchors)}
    template = {"schema": "genesis-g207-open-template-v1",
                "agents": [[a, base.agents[a]] for a in sorted(module)],
                "internal_wires": sorted([[list(p), list(q)] for p, q in base.wires.items()
                                          if p < q and p[0] in module and q[0] in module]),
                "slots": dict(sorted(slots.items()))}
    species = dict(base.agents)
    species[first] = kind
    second, tail, out1, out2 = range(base.next_id, base.next_id + 4)
    species[second] = kind
    species.update((a, "gamma") for a in (tail, out1, out2))
    labels = [[f"b{i}", a, 1] for i, a in enumerate(anchors) if i != label]
    labels += [["tail", tail, 1], ["out1", out1, 1], ["out2", out2, 1]]
    wires = {}

    def edge(p, q):
        assert p not in wires and q not in wires and p != q
        wires[p], wires[q] = q, p

    for p, q in base.wires.items():
        if p < q and first not in (p[0], q[0]):
            edge(p, q)
    for a in (tail, out1, out2):
        edge((a, 0), (a, 2))
    edge((first, arm), (second, 0))
    edge((first, 3 - arm), (out1, 1))
    edge((second, arm), (tail, 1))
    edge((second, 3 - arm), (out2, 1))
    next_id = base.next_id + 4
    peer = base.wires[first, 1]
    if blocked:
        for a, name, target in ((next_id, "blocked_module", peer),
                                (next_id + 1, "blocked_input", (first, 0))):
            species[a] = "gamma"
            edge((a, 0), (a, 2))
            edge((a, 1), target)
            labels.append([name, a, 1])
        next_id += 2
    else:
        edge(peer, (first, 0))
    state = {**base.state(), "agents": sorted([a, s] for a, s in species.items()),
             "next_id": next_id,
             "wires": [[list(p), list(q)] for p, q in wires.items() if p < q]}
    u = Universe.from_state(state)
    closed(u)
    meta = {"module_ids": sorted(module), "template": template, "first": first,
            "second": second, "tail": tail, "outputs": [out1, out2],
            "kind": kind, "arm": arm, "blocked": blocked, "labels": labels,
            "context_ids": sorted(set(species) - module),
            "spectators": {f"b{i}": [a, 1] for i, a in enumerate(anchors) if i != label}}
    return u.state(), meta


def loop_source():
    u = Universe(capacity=20000, fuel=100000)
    u.new_agent("gamma")
    u.new_agent("gamma")
    u.connect((1, 1), (1, 2))
    u.connect((2, 0), (2, 2))
    u.connect((1, 0), (2, 1))
    return u, [2]


def independent_map(u, template, outside, excluded):
    """Solve boundary and internal-edge constraints by global fixed points.

    Every component meets a boundary, so all images are forced; this separately
    checks absent matches as well as positive matches from the shared matcher.
    """
    species = dict(template["agents"])
    slots = template["slots"]
    if set(outside) != set(slots) or len(set(outside.values())) != len(outside):
        return None
    forbidden = set(excluded) | {a for a, _ in outside.values()}
    proposals = {a: set() for a in species}
    for name, (agent, port) in slots.items():
        target = u.wires.get(outside[name])
        if target is None or target[1] != port:
            return None
        proposals[agent].add(target[0])
    while True:
        if any(len(values) > 1 for values in proposals.values()):
            return None
        known = {a: next(iter(values)) for a, values in proposals.items() if values}
        if len(set(known.values())) != len(known):
            return None
        if any(b in forbidden or u.agents.get(b) != species[a] for a, b in known.items()):
            return None
        before = sum(len(values) for values in proposals.values())
        for p, q in template["internal_wires"]:
            for source, target in ((p, q), (q, p)):
                if source[0] in known:
                    actual = u.wires.get((known[source[0]], source[1]))
                    if actual is None or actual[1] != target[1]:
                        return None
                    proposals[target[0]].add(actual[0])
        if sum(len(values) for values in proposals.values()) == before:
            return known if set(known) == set(species) else None


def checked_map(u, meta, phase):
    target = ((meta["first"], 0), (meta["second"], 0), (meta["tail"], 1))[phase]
    outside = {name: tuple(port) for name, port in meta["spectators"].items()}
    outside["input"] = target
    template = meta["template"]
    independent = independent_map(u, template, outside, meta["context_ids"])
    result = match_interface(template, u, outside, meta["context_ids"])
    assert result == independent, "Independent matcher disagreement"
    if result is None:
        return None
    expected_species = dict(template["agents"])
    assert set(result) == set(expected_species) and len(set(result.values())) == len(result)
    assert not set(result.values()) & set(meta["context_ids"])
    assert all(u.agents[result[a]] == s for a, s in expected_species.items())
    required = {}
    for p, q in template["internal_wires"]:
        x, y = (result[p[0]], p[1]), (result[q[0]], q[1])
        required[x], required[y] = y, x
    for name, p in template["slots"].items():
        required[result[p[0]], p[1]] = outside[name]
    assert set(required) == {(result[a], p) for a, s in expected_species.items()
                             for p in range(ARITY[s] + 1)}
    assert all(u.wires.get(p) == q for p, q in required.items())
    return result


def ledger(u, meta, mapping, completed, after, initial_next):
    body = set(mapping.values())
    originals = set(meta["module_ids"])
    context = set(meta["context_ids"]) & set(u.agents)
    adjacency = {a: set() for a in u.agents}
    for p, q in u.wires.items():
        adjacency[p[0]].add(q[0])
    outputs = set()
    codes = []
    valid = True
    for anchor in meta["outputs"][:completed]:
        seen, pending = {anchor}, [anchor]
        while pending:
            a = pending.pop()
            for b in adjacency[a] - seen:
                seen.add(b)
                pending.append(b)
        ids = seen - {anchor}
        valid &= bool(ids) and not bool(ids & (body | context | outputs)) and all(a >= initial_next for a in ids)
        outputs |= ids
        codes.append(json.loads(json.dumps(canon(component(u, ids)))))
    return {"after": after, "mapping": sorted([a, b] for a, b in mapping.items()),
            "original_survivors_in_body": sorted(body & originals),
            "original_module_outside_body": sorted((originals & set(u.agents)) - body),
            "full_turnover": not bool(body & originals),
            "output_agents": sorted(outputs), "output_codes": codes,
            "outputs_native_and_separate": bool(valid),
            "unaccounted_agents": sorted(set(u.agents) - body - context - outputs)}


def verify_run(initial, meta, run, limits):
    assert run["initial"] == initial and run["policy"] in POLICIES
    u = Universe.from_state(initial)
    closed(u)
    initial_match = checked_map(u, meta, 0) is not None
    first = second = before_second = None
    restores, premature = [], []
    unused_spent, support_spent = set(), set()
    originals = set(meta["module_ids"])
    support = set(meta["context_ids"]) - {meta["first"], meta["second"]}
    position = batches = 0
    peak = len(u.agents)
    while True:
        active = u.active_pairs()
        if not active:
            status = "normal" if u.agents else "extinct"
            break
        policy = run["policy"]
        chosen = (list(reversed(active)) if policy == "reverse" else
                  active[:1] if policy == "min" else active[-1:] if policy == "max" else active)
        if position + len(chosen) > limits["steps"]:
            status = "step_cap"
            break
        growth = sum(u.agents[a] != u.agents[b] and "epsilon" not in (u.agents[a], u.agents[b])
                     for a, b in chosen)
        if len(u.agents) + 2 * growth > limits["population"]:
            status = "population_cap"
            break
        stop = position + len(chosen)
        assert batches < len(run["rounds"]) and type(run["rounds"][batches]) is int
        assert run["rounds"][batches] == stop
        assert run["trace"][position:stop] == [list(p) for p in chosen]
        for a, b in chosen:
            if meta["first"] in (a, b):
                assert first is None
                first = position
            if meta["second"] in (a, b):
                assert second is None
                second = position
                current = checked_map(u, meta, 1)
                if current is not None:
                    before_second = ledger(u, meta, current, 1, position, initial["next_id"])
            if second is not None:
                unused_spent.update({a, b} & originals)
            support_spent.update({a, b} & support)
            old = set(u.agents)
            rule = u.rewrite(a, b)
            newborn = sorted(set(u.agents) - old)
            assert position < len(run["events"])
            assert run["events"][position] == {"rule": rule, "born": newborn,
                                                "original_module_consumed": sorted({a, b} & originals)}
            position += 1
            closed(u)
            peak = max(peak, len(u.agents))
            if first is not None and second is None:
                current = checked_map(u, meta, 1)
                if current is not None:
                    restores.append(ledger(u, meta, current, 1, position, initial["next_id"]))
                if any(meta["second"] in p for p in u.active_pairs()) and current is None:
                    premature.append(position)
        batches += 1
    assert position == len(run["trace"]) == len(run["events"]) and batches == len(run["rounds"])
    final_map = checked_map(u, meta, 2)
    final_restore = None if final_map is None else ledger(u, meta, final_map, 2, position, initial["next_id"])

    def clean(record):
        return record is not None and not record["original_module_outside_body"] and not record["unaccounted_agents"] and record["outputs_native_and_separate"]

    accepted = (initial_match and first is not None and second is not None and first < second
                and clean(before_second) and clean(final_restore) and not unused_spent
                and not support_spent and status == "normal"
                and before_second["output_codes"][0] == final_restore["output_codes"][0]
                and final_restore["output_codes"][0] == final_restore["output_codes"][1])
    expected = {"final": u.state(), "status": status, "peak": peak,
                "initial_interface_matches": initial_match, "first_step": first, "second_step": second,
                "restorations_before_second": restores, "before_second": before_second,
                "premature_second_enabled_after": premature, "final_restoration": final_restore,
                "unused_originals_spent_after_second": sorted(unused_spent),
                "prepared_support_consumed": sorted(support_spent),
                "same_interface_reuse": bool(accepted), "causally_ready_reuse": bool(accepted and not premature),
                "endpoint": endpoint(u, meta["labels"])}
    for key, value in expected.items():
        assert run[key] == value, key
    return u


def count_runs(runs, counts):
    counts["contexts"] += 1
    for run in runs:
        counts["runs"] += 1
        counts["steps"] += len(run["trace"])
        counts[run["status"]] += 1
        counts["first_consumed_runs"] += run["first_step"] is not None
        counts["second_consumed_runs"] += run["second_step"] is not None
        counts["restoration_snapshot_runs"] += bool(run["restorations_before_second"])
        counts["restored_at_second_runs"] += run["before_second"] is not None
        counts["terminal_restoration_runs"] += run["final_restoration"] is not None
        counts["same_interface_reuse_runs"] += run["same_interface_reuse"]
        counts["causally_ready_reuse_runs"] += run["causally_ready_reuse"]
        counts["premature_second_runs"] += bool(run["premature_second_enabled_after"])
        counts["unused_original_consumption_runs"] += bool(run["unused_originals_spent_after_second"])
        counts["support_consumption_runs"] += bool(run["prepared_support_consumed"])
        counts["peak_agents"] = max(counts["peak_agents"], run["peak"])
    if all(r["status"] in ("normal", "extinct") for r in runs):
        assert all(r["endpoint"] == runs[0]["endpoint"] for r in runs)
        counts["endpoint_policy_agreements"] += 1


def audit(evidence=None, write=True):
    z = json.loads((ROOT / "g207_evidence.json").read_bytes()) if evidence is None else evidence
    assert z["schema"] == "genesis-g207-v1"
    assert z["limits"] == LIMITS and z["policies"] == POLICIES and z["stages"] == STAGES and z["kinds"] == KINDS
    parent_bytes = (ROOT / "G206_FILE_MANIFEST.json").read_bytes()
    assert hashlib.sha256(parent_bytes).hexdigest() == PARENT_HASH
    inherited = json.loads(parent_bytes)["files"]
    expected_names = {"genesis_kernel.py", "g204_evidence.json", "g064_results.json"}
    assert set(z["source_hashes"]) == expected_names
    for name in expected_names:
        assert hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == z["source_hashes"][name] == inherited[name]
    assert z["source_hashes"]["genesis_kernel.py"] == KERNEL_HASH
    rows = json.loads((ROOT / "g204_evidence.json").read_bytes())["rows"]
    modules = [_source_module(row) for row in rows]
    expected = [(stage, i, label, kind, arm) for stage in STAGES
                for i, (_, anchors, _) in enumerate(modules) for label in range(len(anchors))
                for kind in KINDS for arm in (1, 2)]
    assert [(t["stage"], t["row"], t["input"], t["kind"], t["arm"]) for t in z["trials"]] == expected
    by_stage = {stage: Counter() for stage in STAGES}
    for trial in z["trials"]:
        raw, anchors, normalized = modules[trial["row"]]
        base = raw if trial["stage"] == "raw" else normalized
        initial, meta = prepared(base, anchors, trial["input"], trial["kind"], trial["arm"])
        assert trial["meta"] == meta
        assert [r["policy"] for r in trial["runs"]] == POLICIES
        for run in trial["runs"]:
            verify_run(initial, meta, run, LIMITS)
            assert run["initial_interface_matches"]
        count_runs(trial["runs"], by_stage[trial["stage"]])
    expected_loop = [(kind, blocked, arm) for kind, blocked in (("gamma", False), ("delta", False), ("delta", True)) for arm in (1, 2)]
    assert [(c["kind"], c["blocked"], c["arm"]) for c in z["loop_controls"]] == expected_loop
    loop_stats = Counter()
    loop_policies = []
    for control in z["loop_controls"]:
        base, anchors = loop_source()
        initial, meta = prepared(base, anchors, 0, control["kind"], control["arm"], control["blocked"])
        assert meta == control["meta"] and [r["policy"] for r in control["runs"]] == POLICIES
        for run in control["runs"]:
            verify_run(initial, meta, run, LIMITS)
            assert run["initial_interface_matches"] != control["blocked"]
            loop_policies.append({"kind": control["kind"], "arm": control["arm"], "blocked": control["blocked"],
                                  "policy": run["policy"], "steps": len(run["trace"]),
                                  "same_interface_reuse": run["same_interface_reuse"],
                                  "causally_ready_reuse": run["causally_ready_reuse"],
                                  "premature_second": bool(run["premature_second_enabled_after"]),
                                  "full_turnover_before_second": bool(run["before_second"] and run["before_second"]["full_turnover"])})
        count_runs(control["runs"], loop_stats)
    detector = audit_controls(z["controls"])
    stats = {"source_occurrences": len(rows), "source_motifs": len({r["motif"] for r in rows}),
             "source_boundaries": sum(len(a) for _, a, _ in modules), "contexts": len(expected),
             "main_runs": sum(c["runs"] for c in by_stage.values()),
             "main_steps": sum(c["steps"] for c in by_stage.values()),
             "loop_runs": loop_stats["runs"], "loop_steps": loop_stats["steps"],
             "inherited_baseline_steps": sum(len(row["passive"][0]["trace"]) for row in rows),
             "detector_steps": detector["total_certificate_steps"]}
    stats["total_certificate_steps"] = stats["main_steps"] + stats["loop_steps"] + stats["inherited_baseline_steps"] + stats["detector_steps"]
    result = {"schema": "genesis-g207-audit-v1", "stats": stats,
              "by_stage": {stage: dict(c) for stage, c in by_stage.items()},
              "loop_controls": dict(loop_stats), "loop_policies": loop_policies, "detector_controls": detector}
    if write:
        (ROOT / "g207_audit.json").write_bytes((json.dumps(result, sort_keys=True, separators=(",", ":")) + "\n").encode("utf-8"))
    return result


if __name__ == "__main__":
    print(json.dumps(audit(), indent=2))
