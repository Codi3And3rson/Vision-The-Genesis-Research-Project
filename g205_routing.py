"""Native payload/consumer tests of every observed G-205 labelled route.

Candidate selection uses inert-interface observations. Payload and receiver
contexts are then prepared before execution, so routing is tested again in the
active graph rather than inferred from the inert observation alone.
"""

from collections import Counter

from genesis_kernel import Universe
from g205_research import LIMITS, POLICIES, closed, endpoint, execute, observe, prepare


SCHEMA = "genesis-g205-routing-v1"


def selected_pairs(trials):
    out = []
    for trial_index, trial in enumerate(trials):
        for pair in trial["contract"]["label_pairs"]:
            spectator = [name for name in pair if name.startswith("b")]
            auxiliary = [name for name in pair if name.startswith("input_aux")]
            assert trial["kind"] in ("gamma", "delta")
            assert len(spectator) == len(auxiliary) == 1
            out.append((trial_index, spectator[0], auxiliary[0]))
    return out


def prepare_routing(row, input_label, kind, spectator, auxiliary, active):
    """Install payload and receiver in one prepared closed graph."""
    assert type(active) is bool and kind in ("gamma", "delta")
    u, meta = prepare(row, input_label, kind)
    labelled = {name: (agent, port) for name, agent, port in meta["labels"]}
    receiver, receiver_port = labelled[spectator]
    payload, payload_port = labelled[auxiliary]
    assert receiver_port == payload_port == 1
    meta["labels"] = [label for label in meta["labels"] if label[0] not in (spectator, auxiliary)]
    if not active:
        meta["labels"].append(["inactive_payload", payload, 1])

    def uncap(agent):
        partner = u.wires[(agent, 1)]
        for port in range(3):
            other = u.wires.pop((agent, port), None)
            if other is not None:
                u.wires.pop(other, None)
        return partner

    if active:
        partner = uncap(payload)
        u.agents[payload] = "epsilon"
        u.connect(partner, (payload, 0))
    partner = uncap(receiver)
    u.connect(partner, (receiver, 0))
    for port in (1, 2):
        anchor = u.new_agent("gamma")
        u.connect((anchor, 0), (anchor, 2))
        u.connect((receiver, port), (anchor, 1))
        meta["labels"].append([f"receiver_aux{port}", anchor, 1])
    meta.update({"consumer": receiver, "payload": payload, "payload_active": active,
                 "routed_spectator": spectator, "routed_auxiliary": auxiliary,
                 "receiver_initially_ready": any(receiver in p for p in u.active_pairs())})
    closed(u)
    return u, meta


def routing_observation(initial, meta, trace):
    """Read native events to distinguish exact delivery from erosion effects."""
    u = Universe.from_state(initial)
    receiver, payload = meta["consumer"], meta["payload"]
    active = meta["payload_active"]
    provenance = {payload: set()} if active else {}
    out = {
        "receiver_event": None, "receiver_partner": None,
        "receiver_partner_species": None, "payload_event": None,
        "original_payload_delivered": False,
        "payload_descendant_delivered": False,
        "payload_causal_steps": [], "route_activation_event": None,
        "route_activation_pair": None, "receiver_newborn_outputs": [],
    }
    if active and u.wires.get((payload, 0)) == (receiver, 0):
        out["route_activation_event"] = -1
    for index, pair in enumerate(trace):
        a, b = pair
        if payload in pair:
            out["payload_event"] = index
        history = set().union(*(provenance[n] for n in pair if n in provenance))
        touched = any(n in provenance for n in pair)
        is_receiver = receiver in pair
        if is_receiver:
            partner = b if a == receiver else a
            out.update({"receiver_event": index, "receiver_partner": partner,
                        "receiver_partner_species": u.agents[partner],
                        "original_payload_delivered": active and partner == payload,
                        "payload_descendant_delivered": active and partner in provenance,
                        "payload_causal_steps": sorted(history | {index}) if touched else []})
        next_id = u.next_id
        u.rewrite(a, b)
        born = list(range(next_id, u.next_id))
        if touched:
            for n in born:
                provenance[n] = history | {index}
        if is_receiver:
            for label, anchor, port in meta["labels"]:
                if label.startswith("receiver_aux"):
                    partner = u.wires[(anchor, port)]
                    if partner[0] in born:
                        out["receiver_newborn_outputs"].append(
                            {"label": label, "agent": partner[0],
                             "species": u.agents[partner[0]], "port": partner[1]})
        if (active and out["route_activation_event"] is None
                and u.wires.get((payload, 0)) == (receiver, 0)):
            out["route_activation_event"] = index
            out["route_activation_pair"] = list(pair)
    observation = observe(u, meta["labels"])
    out["final_receiver_outputs"] = {k: v for k, v in observation.items() if k.startswith("receiver_aux")}
    out["final_label_pairs"] = sorted(
        [a, value[1]] for a, value in observation.items()
        if value[0] == "label" and a < value[1])
    return out


def _contrast(active, passive):
    a, p = active["routing"], passive["routing"]
    return {
        "policy": active["policy"],
        "active_receiver_consumed": a["receiver_event"] is not None,
        "passive_receiver_consumed": p["receiver_event"] is not None,
        "active_only_consumption": a["receiver_event"] is not None and p["receiver_event"] is None,
        "original_payload_delivered": a["original_payload_delivered"],
        "payload_descendant_delivered": a["payload_descendant_delivered"],
        "binary_stimulus_opens_route": (a["route_activation_event"] is not None
                                        and a["route_activation_event"] >= 0
                                        and a["route_activation_event"] == active["accepted_step"]),
        "delivery_after_stimulus": (active["accepted_step"] is not None
                                    and a["receiver_event"] is not None
                                    and active["accepted_step"] < a["receiver_event"]),
        "active_output_is_two_epsilons": list(a["final_receiver_outputs"].values()) == [["agent", "epsilon", 0]] * 2,
        "output_changed": a["final_receiver_outputs"] != p["final_receiver_outputs"],
    }


def _summary(cases):
    counts = Counter({"selected_pairs": len(cases), "runs": 0, "steps": 0})
    for case in cases:
        counts[f"{case['kind']}_pairs"] += 1
        for mode in ("active", "passive"):
            for run in case["cases"][mode]["runs"]:
                counts["runs"] += 1
                counts["steps"] += len(run["trace"])
                counts[f"{mode}_{run['status']}"] += 1
        for key in ("active_only_consumption", "original_payload_delivered", "payload_descendant_delivered",
                    "binary_stimulus_opens_route", "delivery_after_stimulus",
                    "active_output_is_two_epsilons", "output_changed", "passive_receiver_consumed"):
            counts[f"{key}_all_policies"] += all(c[key] for c in case["contrasts"])
        counts["initially_dormant_receivers"] += all(not case["cases"][mode]["meta"]["receiver_initially_ready"]
                                                     for mode in ("active", "passive"))
        counts["active_endpoint_policy_agreements"] += len({repr(r["endpoint"]) for r in case["cases"]["active"]["runs"]}) == 1
        counts["passive_endpoint_policy_agreements"] += len({repr(r["endpoint"]) for r in case["cases"]["passive"]["runs"]}) == 1
    return dict(counts)


def run_routing(trials, source_rows):
    cases = []
    for trial_index, spectator, auxiliary in selected_pairs(trials):
        trial = trials[trial_index]
        row = source_rows[trial["row"]]
        case = {"trial_index": trial_index, "row": trial["row"], "input": trial["input"],
                "kind": trial["kind"], "pair": [spectator, auxiliary], "cases": {}}
        for mode, active in (("active", True), ("passive", False)):
            u, meta = prepare_routing(row, trial["input"], trial["kind"], spectator, auxiliary, active)
            runs = []
            for policy in POLICIES:
                run = execute(u.state(), meta, policy)
                run["routing"] = routing_observation(run["initial"], meta, run["trace"])
                runs.append(run)
            case["cases"][mode] = {"meta": meta, "runs": runs}
        case["contrasts"] = [_contrast(a, p) for a, p in zip(case["cases"]["active"]["runs"], case["cases"]["passive"]["runs"])]
        cases.append(case)
    return {"schema": SCHEMA, "cases": cases, "summary": _summary(cases)}


def _audit_run(run, meta):
    """Replay the retained scheduler certificate without calling execute."""
    u = Universe.from_state(run["initial"])
    peak = len(u.agents)
    position = 0
    accepted = consumed = None
    rules = Counter()
    receiver, payload = meta["consumer"], meta["payload"]
    actual_route = {
        "receiver_event": None, "receiver_partner": None,
        "receiver_partner_species": None, "payload_event": None,
        "original_payload_delivered": False, "payload_descendant_delivered": False,
        "payload_causal_steps": [], "route_activation_event": None,
        "route_activation_pair": None, "receiver_newborn_outputs": [],
    }
    if meta["payload_active"] and u.wires.get((payload, 0)) == (receiver, 0):
        actual_route["route_activation_event"] = -1
    # Independent provenance representation: each newborn points to its birth
    # event and the two consumed parents, rather than inheriting a path set.
    ancestry = {}

    def payload_lineage(agent):
        if meta["payload_active"] and agent == payload:
            return set()
        if agent not in ancestry:
            return None
        step, parents = ancestry[agent]
        paths = [payload_lineage(parent) for parent in parents]
        paths = [path for path in paths if path is not None]
        return set.union({step}, *paths) if paths else None

    for end in run["rounds"]:
        pairs = u.active_pairs()
        if run["policy"] == "reverse":
            pairs.reverse()
        elif run["policy"] == "min":
            pairs = pairs[:1]
        elif run["policy"] == "max":
            pairs = pairs[-1:]
        assert type(end) is int and end == position + len(pairs)
        assert pairs and run["trace"][position:end] == [list(p) for p in pairs]
        assert end <= LIMITS["steps"]
        growth = sum({u.agents[a], u.agents[b]} == {"gamma", "delta"} for a, b in pairs)
        assert len(u.agents) + 2 * growth <= LIMITS["population"]
        for pair in pairs:
            if meta["stimulus"] in pair:
                accepted = position
            if meta["consumer"] in pair:
                consumed = position
                partner = pair[0] if pair[1] == receiver else pair[1]
                path = payload_lineage(partner)
                actual_route.update({
                    "receiver_event": position, "receiver_partner": partner,
                    "receiver_partner_species": u.agents[partner],
                    "original_payload_delivered": bool(meta["payload_active"] and partner == payload),
                    "payload_descendant_delivered": path is not None,
                    "payload_causal_steps": sorted(path | {position}) if path is not None else [],
                })
            if payload in pair:
                actual_route["payload_event"] = position
            old_agents = set(u.agents)
            rules[u.rewrite(*pair)] += 1
            newborn = set(u.agents) - old_agents
            for agent in newborn:
                ancestry[agent] = (position, pair)
            if receiver in pair:
                for name, anchor, port in meta["labels"]:
                    if name.startswith("receiver_aux"):
                        agent, other_port = u.wires[(anchor, port)]
                        if agent in newborn:
                            actual_route["receiver_newborn_outputs"].append(
                                {"label": name, "agent": agent, "species": u.agents[agent], "port": other_port})
            if (meta["payload_active"] and actual_route["route_activation_event"] is None
                    and u.wires.get((payload, 0)) == (receiver, 0)):
                actual_route["route_activation_event"] = position
                actual_route["route_activation_pair"] = list(pair)
            position += 1
            peak = max(peak, len(u.agents))
            closed(u)
    assert position == len(run["trace"])
    assert u.state() == run["final"]
    remaining = u.active_pairs()
    if not remaining:
        status = "normal" if u.agents else "extinct"
    else:
        if run["policy"] == "reverse":
            remaining.reverse()
        elif run["policy"] == "min":
            remaining = remaining[:1]
        elif run["policy"] == "max":
            remaining = remaining[-1:]
        growth = sum({u.agents[a], u.agents[b]} == {"gamma", "delta"} for a, b in remaining)
        if position + len(remaining) > LIMITS["steps"]:
            status = "step_cap"
        else:
            assert len(u.agents) + 2 * growth > LIMITS["population"]
            status = "population_cap"
    assert run["status"] == status and run["peak"] == peak
    assert run["accepted_step"] == accepted and run["consumer_step"] == consumed
    assert run["rules"] == dict(rules)
    observed = observe(u, meta["labels"])
    assert run["observation"] == observed
    assert run["endpoint"] == endpoint(u, meta["labels"])
    assert run["module_survivors"] == sorted(set(meta["module_ids"]) & set(u.agents))
    actual_route["final_receiver_outputs"] = {
        name: observed[name] for name, _, _ in meta["labels"] if name.startswith("receiver_aux")}
    actual_route["final_label_pairs"] = sorted(
        [name, value[1]] for name, value in observed.items()
        if value[0] == "label" and name < value[1])
    assert run["routing"] == actual_route
    if actual_route["original_payload_delivered"]:
        assert not meta["receiver_initially_ready"]
        assert 0 <= actual_route["route_activation_event"] == accepted < consumed
        assert meta["stimulus"] in actual_route["route_activation_pair"]
        assert len(actual_route["receiver_newborn_outputs"]) == 2
        assert all(o["species"] == "epsilon" and o["port"] == 0
                   for o in actual_route["receiver_newborn_outputs"])
    return actual_route, accepted


def _independent_preparation(row, input_label, kind, spectator, auxiliary, active):
    """Build expected topology directly from source edges, without prepare."""
    source = row["passive"][0]
    base = Universe.from_state(source["initial"])
    anchors = source["anchors"]
    stimulus = anchors[input_label]
    receiver = anchors[int(spectator[1:])]
    arm = int(auxiliary[len("input_aux"):])
    assert arm in (1, 2) and stimulus != receiver
    first = base.next_id
    input_caps = [first, first + 1]
    output_caps = [first + 2, first + 3]
    payload = input_caps[arm - 1]
    agents = dict(base.agents)
    agents[stimulus] = kind
    agents.update((a, "gamma") for a in input_caps + output_caps)
    if active:
        agents[payload] = "epsilon"
    edges = [(a, b) for a, b in base.wires.items()
             if a < b and a[0] not in (stimulus, receiver) and b[0] not in (stimulus, receiver)]
    edges += [((stimulus, 0), base.wires[(stimulus, 1)]),
              ((receiver, 0), base.wires[(receiver, 1)])]
    for port, cap in enumerate(input_caps, 1):
        if active and cap == payload:
            edges.append(((stimulus, port), (cap, 0)))
        else:
            edges += [((stimulus, port), (cap, 1)), ((cap, 0), (cap, 2))]
    for port, cap in enumerate(output_caps, 1):
        edges += [((receiver, port), (cap, 1)), ((cap, 0), (cap, 2))]
    state = {**source["initial"], "agents": sorted([a, s] for a, s in agents.items()),
             "wires": [[list(a), list(b)] for a, b in edges], "next_id": first + 4}
    u = Universe.from_state(state)
    closed(u)
    labels = [[f"b{i}", a, 1] for i, a in enumerate(anchors) if i != input_label and a != receiver]
    labels += [[f"input_aux{port}", cap, 1] for port, cap in enumerate(input_caps, 1) if cap != payload]
    if not active:
        labels += [["inactive_payload", payload, 1]]
    labels += [[f"receiver_aux{port}", cap, 1] for port, cap in enumerate(output_caps, 1)]
    meta = {"labels": labels, "module_ids": sorted(set(base.agents) - set(anchors)),
            "stimulus": stimulus, "consumer": receiver,
            "initially_ready": any(stimulus in pair for pair in u.active_pairs()),
            "payload": payload, "payload_active": active,
            "routed_spectator": spectator, "routed_auxiliary": auxiliary,
            "receiver_initially_ready": any(receiver in pair for pair in u.active_pairs())}
    return u, meta


def audit_routing(data, trials, source_rows):
    assert data["schema"] == SCHEMA
    expected = selected_pairs(trials)
    assert len(data["cases"]) == len(expected)
    for case, (index, spectator, auxiliary) in zip(data["cases"], expected):
        trial = trials[index]
        assert case["trial_index"] == index and case["pair"] == [spectator, auxiliary]
        assert (case["row"], case["input"], case["kind"]) == (trial["row"], trial["input"], trial["kind"])
        observations = {}
        for mode, active in (("active", True), ("passive", False)):
            u, meta = _independent_preparation(source_rows[trial["row"]], trial["input"], trial["kind"], spectator, auxiliary, active)
            retained = case["cases"][mode]
            assert retained["meta"] == meta
            assert [r["policy"] for r in retained["runs"]] == list(POLICIES)
            observations[mode] = []
            for run in retained["runs"]:
                assert run["initial"] == u.state()
                observations[mode].append(_audit_run(run, meta))
        actual_contrasts = []
        for policy, (a, accepted), (p, _) in zip(POLICIES, observations["active"], observations["passive"]):
            actual_contrasts.append({
                "policy": policy,
                "active_receiver_consumed": a["receiver_event"] is not None,
                "passive_receiver_consumed": p["receiver_event"] is not None,
                "active_only_consumption": a["receiver_event"] is not None and p["receiver_event"] is None,
                "original_payload_delivered": a["original_payload_delivered"],
                "payload_descendant_delivered": a["payload_descendant_delivered"],
                "binary_stimulus_opens_route": a["route_activation_event"] is not None and a["route_activation_event"] >= 0 and a["route_activation_event"] == accepted,
                "delivery_after_stimulus": accepted is not None and a["receiver_event"] is not None and accepted < a["receiver_event"],
                "active_output_is_two_epsilons": list(a["final_receiver_outputs"].values()) == [["agent", "epsilon", 0]] * 2,
                "output_changed": a["final_receiver_outputs"] != p["final_receiver_outputs"],
            })
        assert case["contrasts"] == actual_contrasts
    assert data["summary"] == _summary(data["cases"])
    return data["summary"]


if __name__ == "__main__":
    import json
    from g205_research import read
    data = run_routing(read("g205_evidence.json")["trials"], read("g204_evidence.json")["rows"])
    print(json.dumps(data["summary"], indent=2))
