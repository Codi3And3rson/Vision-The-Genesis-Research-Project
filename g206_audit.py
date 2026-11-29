"""Independent preparation, native replay, and accounting for G-206.

No call to prepare_two, execute_two, contrasts, or the experiment observer.
The founding kernel and graph canonicalization routines are shared.
"""
from collections import Counter
import hashlib
import json

from genesis_kernel import ARITY, Universe
from g064_recurrence import canon
from g181_research import component
from g205_audit import _source_module
from g205_research import ROOT, endpoint
from g206_controls import audit_controls

KERNEL_HASH = "67ae1afcbac32ca8d6422c95c331dfda5bba367cda8d6d4cfd2b85b9cec1ace2"
PARENT_HASH = "b82de20e51e2e70f2fa731f18b8f67905f8347e94eb6c7bc0614498c335efcc0"
SPEC_POLICIES = ["batch", "reverse", "min", "max"]
SPEC_MODES = ["epsilon", "gamma", "delta", "passive", "first_off"]
SPEC_LIMITS = {"steps": 256, "population": 160}


def _closed(u):
    u.validate()
    assert len(u.wires) == sum(ARITY[s] + 1 for s in u.agents.values())


def _observe(u, labels):
    names = {agent: name for name, agent, port in labels}
    assert len(names) == len(labels) == len({name for name, _, _ in labels})
    result = {}
    for name, agent, port in labels:
        assert port == 1 and u.agents[agent] == "gamma"
        assert u.wires[agent, 0] == (agent, 2)
        other, other_port = u.wires[agent, 1]
        result[name] = ["label", names[other]] if other in names else ["agent", u.agents[other], other_port]
    return result


def _shape(u, ids):
    return json.loads(json.dumps(canon(component(u, set(ids)))))


def prepared(base, anchors, route, boundary, mode):
    """Reconstruct all labelled agents and edges from the inherited source."""
    assert mode in SPEC_MODES
    assert route["kind"] in ("gamma", "delta")
    first = anchors[route["input"]]
    receiver_index = int(route["pair"][0][1:])
    receiver, second = anchors[receiver_index], anchors[boundary]
    assert len({first, receiver, second}) == 3
    arm = int(route["pair"][1][len("input_aux"):])
    assert arm in (1, 2)
    caps = [base.next_id, base.next_id + 1]
    payload = caps[arm - 1]
    agents = dict(base.agents)
    agents[first] = route["kind"]
    agents.update((a, "gamma") for a in caps)
    kind = "epsilon" if mode == "first_off" else mode
    agents[second] = "gamma" if kind == "passive" else kind
    labels = [[f"b{i}", a, 1] for i, a in enumerate(anchors)
              if i not in (route["input"], receiver_index, boundary)]
    labels += [[f"input_aux{port}", a, 1] for port, a in enumerate(caps, 1) if a != payload]
    edges = {}

    def edge(a, b):
        assert a not in edges and b not in edges
        edges[a], edges[b] = b, a

    replaced = {first, receiver, second}
    for a, b in base.wires.items():
        if a < b and a[0] not in replaced and b[0] not in replaced:
            edge(a, b)
    first_peer = base.wires[first, 1]
    if mode != "first_off":
        edge((first, 0), first_peer)
    for port, cap in enumerate(caps, 1):
        if cap == payload:
            edge((first, port), (payload, 0))
        else:
            edge((first, port), (cap, 1))
            edge((cap, 0), (cap, 2))
    edge((receiver, 0), base.wires[receiver, 1])
    edge((receiver, 2), base.wires[second, 1])
    edge((payload, 1), (second, 1 if kind == "passive" else 0))
    next_id = base.next_id + 2

    def add_anchor(name, peer):
        nonlocal next_id
        a = next_id
        next_id += 1
        agents[a] = "gamma"
        edge((a, 0), (a, 2))
        edge((a, 1), peer)
        labels.append([name, a, 1])
        return a

    if kind == "passive":
        edge((second, 0), (second, 2))
        labels.append(["inactive_second", second, 1])
    elif kind in ("gamma", "delta"):
        add_anchor("second_aux1", (second, 1))
        add_anchor("second_aux2", (second, 2))
    ack_a = add_anchor("ack_payload", (payload, 2))
    ack_b = add_anchor("ack_receiver", (receiver, 1))
    if mode == "first_off":
        add_anchor("blocked_first_input", (first, 0))
        add_anchor("blocked_first_module", first_peer)
    state = {**base.state(), "next_id": next_id,
             "agents": sorted([a, s] for a, s in agents.items()),
             "wires": [[list(a), list(b)] for a, b in edges.items() if a < b]}
    u = Universe.from_state(state)
    _closed(u)
    metadata = {"labels": labels, "module_ids": sorted(set(base.agents) - set(anchors)),
                "first": first, "gate": [payload, receiver], "second": second,
                "second_kind": kind, "second_boundary": boundary, "mode": mode,
                "acknowledgements": [ack_a, ack_b],
                "spectators": [name for name, _, _ in labels if name.startswith("b") and name[1:].isdigit()],
                "initial_second_ready": any(second in p for p in u.active_pairs())}
    assert not metadata["initial_second_ready"]
    return u.state(), metadata


def verify_run(initial, meta, run, limits):
    assert run["initial"] == initial and run["policy"] in SPEC_POLICIES
    u = Universe.from_state(initial)
    _closed(u)
    originals = set(meta["module_ids"])
    initial_shape = _shape(u, originals)
    # Independently recompute original-module ancestry from each native birth.
    origins = {a: frozenset({a}) for a in originals}
    ancestry = {a: origins.get(a, frozenset()) for a in u.agents}
    first = gate = second = ready = None
    partner = after_gate = after_second = gate_shape = None
    position = batches = 0
    peak = len(u.agents)
    rules = Counter()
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
        assert run["trace"][position:stop] == [list(pair) for pair in chosen]
        for a, b in chosen:
            if meta["first"] in (a, b):
                assert first is None
                first = position
            is_gate = {a, b} == set(meta["gate"])
            if is_gate:
                assert gate is None
                gate = position
            is_second = meta["second"] in (a, b)
            if is_second:
                assert second is None
                second = position
                other = b if a == meta["second"] else a
                partner = {"agent": other, "species": u.agents[other],
                           "module_ancestors": sorted(ancestry[other]),
                           "original_module_agent": other in originals}
            old_agents = set(u.agents)
            parent_origins = ancestry[a] | ancestry[b]
            rule = u.rewrite(a, b)
            newborn = sorted(set(u.agents) - old_agents)
            for agent in newborn:
                ancestry[agent] = parent_origins
            assert position < len(run["events"])
            assert run["events"][position] == {"rule": rule, "born": newborn,
                                                "module_ancestors": sorted(parent_origins)}
            rules[rule] += 1
            if ready is None and any(meta["second"] in p for p in u.active_pairs()):
                ready = position
            live = [a for a in u.agents if ancestry[a]]
            if is_gate:
                after_gate = live
                gate_shape = _shape(u, live) == initial_shape
            if is_second:
                after_second = live
            position += 1
            peak = max(peak, len(u.agents))
            _closed(u)
        batches += 1
    assert position == len(run["trace"]) == len(run["events"])
    assert batches == len(run["rounds"])
    assert run["final"] == u.state() and run["status"] == status
    assert run["peak"] == peak and run["rules"] == dict(rules)
    for key, actual in (("first_step", first), ("gate_step", gate), ("second_step", second),
                        ("second_ready_step", ready), ("second_partner", partner),
                        ("module_lineage_after_gate", after_gate),
                        ("module_lineage_after_second", after_second),
                        ("original_open_shape_after_gate", gate_shape)):
        assert run[key] == actual, key
    live = sorted(a for a in u.agents if ancestry[a])
    assert run["module_lineage_final"] == live
    assert run["original_open_shape_final"] == (_shape(u, live) == initial_shape)
    ack_a, ack_b = meta["acknowledgements"]
    ack = u.wires[ack_a, 1] == (ack_b, 1)
    assert run["acknowledged"] == ack
    assert run["observation"] == _observe(u, meta["labels"])
    assert run["endpoint"] == endpoint(u, meta["labels"])
    # No-second-copy topology is established by prepared(); these order checks
    # separately exclude a premature or scaffold-only second interaction.
    assert ack == (gate is not None)
    if gate is not None:
        assert first is not None and first < gate
    if ready is not None:
        assert gate is not None and gate <= ready
    if second is not None:
        assert first is not None and gate is not None and first < gate < second
        assert ready is not None and gate <= ready < second
        assert partner["module_ancestors"]
        assert not meta["initial_second_ready"]
    if meta["mode"] == "passive":
        assert second is None and ready is None
    if meta["mode"] == "first_off":
        assert first is gate is second is ready is None and not ack
    return u


def _expected_contrasts(variants):
    result = {}
    for kind in ("epsilon", "gamma", "delta"):
        metadata = variants[kind]["meta"]
        values = []
        for active, passive in zip(variants[kind]["runs"], variants["passive"]["runs"]):
            contact = (active["second_partner"] is not None and bool(active["second_partner"]["module_ancestors"])
                       and active["first_step"] is not None and active["gate_step"] is not None
                       and active["second_step"] is not None
                       and active["first_step"] < active["gate_step"] < active["second_step"])
            changed = sorted(name for name in metadata["spectators"]
                             if active["observation"][name] != passive["observation"][name])
            values.append({"policy": active["policy"], "sequential_module_contact": bool(contact),
                           "changed_spectators": changed, "sequential_response": bool(contact and changed)})
        result[kind] = values
    return result


def audit(evidence=None, write=True):
    z = json.loads((ROOT / "g206_evidence.json").read_bytes()) if evidence is None else evidence
    assert z["schema"] == "genesis-g206-v1"
    assert z["limits"] == SPEC_LIMITS and z["policies"] == SPEC_POLICIES and z["modes"] == SPEC_MODES
    expected_names = {"genesis_kernel.py", "g204_evidence.json", "g205_evidence.json"}
    assert set(z["hashes"]) == expected_names
    parent_bytes = (ROOT / "G205_FILE_MANIFEST.json").read_bytes()
    assert hashlib.sha256(parent_bytes).hexdigest() == PARENT_HASH
    inherited = json.loads(parent_bytes)["files"]
    for name in expected_names:
        actual = hashlib.sha256((ROOT / name).read_bytes()).hexdigest()
        assert z["hashes"][name] == actual == inherited[name]
    assert z["hashes"]["genesis_kernel.py"] == KERNEL_HASH
    previous = json.loads((ROOT / "g205_evidence.json").read_bytes())
    rows = json.loads((ROOT / "g204_evidence.json").read_bytes())["rows"]
    modules = [_source_module(row) for row in rows]
    routes = previous["routing"]["cases"]
    # Reconstruct retained G-205 routing selection from exact labelled observations.
    selected = []
    for i, trial in enumerate(previous["trials"]):
        observations = trial["runs"][0]["observation"]
        pairs = sorted([name, value[1]] for name, value in observations.items()
                       if value[0] == "label" and name < value[1])
        assert pairs == trial["contract"]["label_pairs"]
        for spectator, auxiliary in pairs:
            assert spectator.startswith("b") and auxiliary.startswith("input_aux")
            selected.append((i, spectator, auxiliary))
    assert [(r["trial_index"], *r["pair"]) for r in routes] == selected
    expected = [(i, b) for i, route in enumerate(routes)
                for b in range(len(modules[route["row"]][1]))
                if b not in (route["input"], int(route["pair"][0][1:]))]
    assert [(p["route_index"], p["second_boundary"]) for p in z["placements"]] == expected
    stats = Counter()
    by_kind = {kind: Counter() for kind in SPEC_MODES}
    touched_motifs = set()
    response_motifs = set()
    for placement in z["placements"]:
        route = routes[placement["route_index"]]
        assert placement["row"] == route["row"]
        base, anchors, _ = modules[route["row"]]
        variants = placement["cases"]
        assert set(variants) == set(SPEC_MODES)
        for kind in SPEC_MODES:
            initial, metadata = prepared(base, anchors, route, placement["second_boundary"], kind)
            variant = variants[kind]
            assert variant["meta"] == metadata
            runs = variant["runs"]
            assert [run["policy"] for run in runs] == SPEC_POLICIES
            c = by_kind[kind]
            c["placements"] += 1
            for run in runs:
                verify_run(initial, metadata, run, z["limits"])
                stats["replayed_runs"] += 1
                stats["replayed_steps"] += len(run["trace"])
                c["runs"] += 1
                c[run["status"]] += 1
                c["steps"] += len(run["trace"])
                c["peak_agents"] = max(c["peak_agents"], run["peak"])
            if all(run["status"] in ("normal", "extinct") for run in runs):
                assert all(run["endpoint"] == runs[0]["endpoint"] for run in runs)
                c["endpoint_policy_agreements"] += 1
            first_run = runs[0]
            c["first_input_consumed"] += first_run["first_step"] is not None
            c["gate_released"] += first_run["gate_step"] is not None
            c["second_input_consumed"] += first_run["second_step"] is not None
            c["second_input_dormant"] += first_run["second_step"] is None
            c["original_module_partner"] += bool(first_run["second_partner"] and first_run["second_partner"]["original_module_agent"])
            c["descendant_module_partner"] += bool(first_run["second_partner"] and not first_run["second_partner"]["original_module_agent"])
            c["open_shape_matches_after_gate"] += first_run["original_open_shape_after_gate"] is True
            c["open_shape_matches_final"] += first_run["original_open_shape_final"]
        contrasts = _expected_contrasts(variants)
        assert placement["contrasts"] == contrasts
        for kind, values in contrasts.items():
            c = by_kind[kind]
            c["sequential_contacts_all_policies"] += all(v["sequential_module_contact"] for v in values)
            c["sequential_responses_all_policies"] += all(v["sequential_response"] for v in values)
            c["changed_spectators_batch"] += len(values[0]["changed_spectators"])
            response_partner = variants[kind]["runs"][0]["second_partner"]
            c["response_original_partners_batch"] += bool(values[0]["sequential_response"] and response_partner["original_module_agent"])
            c["response_descendant_partners_batch"] += bool(values[0]["sequential_response"] and not response_partner["original_module_agent"])
            if all(v["sequential_module_contact"] for v in values):
                touched_motifs.add(rows[route["row"]]["motif"])
            if all(v["sequential_response"] for v in values):
                response_motifs.add(rows[route["row"]]["motif"])
    control_stats = audit_controls(z["controls"])
    stats.update(placements=len(expected), first_routes=len(routes), original_occurrences=len(rows),
                 eligible_first_routes=len({p["route_index"] for p in z["placements"]}),
                 eligible_occurrences=len({p["row"] for p in z["placements"]}),
                 eligible_motifs=len({rows[p["row"]]["motif"] for p in z["placements"]}),
                 source_motifs=len({row["motif"] for row in rows}),
                 motifs_with_sequential_contact=len(touched_motifs), motifs_with_sequential_response=len(response_motifs),
                 inherited_baseline_steps=sum(len(row["passive"][0]["trace"]) for row in rows),
                 control_runs=control_stats["runs"], control_steps=control_stats["steps"])
    stats["total_certificate_steps"] = stats["replayed_steps"] + stats["inherited_baseline_steps"] + stats["control_steps"]
    result = {"schema": "genesis-g206-audit-v1", "stats": dict(stats),
              "by_mode": {kind: dict(c) for kind, c in by_kind.items()}, "controls": control_stats}
    if write:
        (ROOT / "g206_audit.json").write_bytes((json.dumps(result, sort_keys=True, separators=(",", ":")) + "\n").encode("utf-8"))
    return result


if __name__ == "__main__":
    print(json.dumps(audit(), indent=2))
