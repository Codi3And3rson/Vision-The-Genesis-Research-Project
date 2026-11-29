"""G-206: native release of a second input into one extracted module.

The second input uses a distinct original boundary. Sequential residual work
is measured separately from restoration or same-port reusable operation.
"""
from collections import Counter
import hashlib
import json

from genesis_kernel import Universe
from g064_recurrence import canon
from g181_research import component
from g205_research import ROOT, POLICIES, closed, endpoint, observe, prepare, read

LIMITS = {"steps": 256, "population": 160}
MODES = ("epsilon", "gamma", "delta", "passive", "first_off")


def dump(name, value):
    (ROOT / name).write_bytes((json.dumps(value, sort_keys=True, separators=(",", ":")) + "\n").encode("utf-8"))


def candidates(previous, rows):
    return [(i, boundary) for i, route in enumerate(previous["routing"]["cases"])
            for boundary in range(len(rows[route["row"]]["passive"][0]["anchors"]))
            if boundary not in (route["input"], int(route["pair"][0][1:]))]


def prepare_two(row, route, boundary, mode):
    """Build the full input queue, gate, and single module before execution."""
    assert mode in MODES
    u, meta = prepare(row, route["input"], route["kind"])
    by_name = {name: agent for name, agent, _ in meta["labels"]}
    receiver = by_name[route["pair"][0]]
    payload = by_name[route["pair"][1]]
    second = by_name[f"b{boundary}"]
    assert len({receiver, payload, second}) == 3
    meta["labels"] = [label for label in meta["labels"] if label[1] not in (receiver, payload, second)]

    def detach(anchor):
        peer = u.wires[anchor, 1]
        for port in range(3):
            partner = u.wires.pop((anchor, port), None)
            if partner is not None:
                u.wires.pop(partner, None)
        return peer

    def cap(name, peer):
        agent = u.new_agent("gamma")
        u.connect((agent, 0), (agent, 2))
        u.connect((agent, 1), peer)
        meta["labels"].append([name, agent, 1])
        return agent

    receiver_peer, payload_peer, second_peer = detach(receiver), detach(payload), detach(second)
    # Payload and receiver are gamma. Crossed annihilation joins P1 to R2.
    u.connect((receiver, 0), receiver_peer)
    u.connect((payload, 0), payload_peer)
    u.connect((receiver, 2), second_peer)
    kind = "epsilon" if mode == "first_off" else mode
    if kind == "passive":
        u.connect((second, 0), (second, 2))
        u.connect((payload, 1), (second, 1))
        meta["labels"].append(["inactive_second", second, 1])
    else:
        u.agents[second] = kind
        u.connect((payload, 1), (second, 0))
        if kind != "epsilon":
            for port in (1, 2):
                cap(f"second_aux{port}", (second, port))
    ack_payload = cap("ack_payload", (payload, 2))
    ack_receiver = cap("ack_receiver", (receiver, 1))
    if mode == "first_off":
        first = meta["stimulus"]
        peer = u.wires.pop((first, 0))
        del u.wires[peer]
        cap("blocked_first_input", (first, 0))
        cap("blocked_first_module", peer)
    meta.update(first=meta.pop("stimulus"), gate=[payload, receiver], second=second,
                second_kind=kind, second_boundary=boundary, mode=mode,
                acknowledgements=[ack_payload, ack_receiver],
                spectators=[name for name, _, _ in meta["labels"] if name.startswith("b") and name[1:].isdigit()])
    meta.pop("consumer")
    meta.pop("initially_ready")
    meta["initial_second_ready"] = any(second in pair for pair in u.active_pairs())
    closed(u)
    return u, meta


def open_module_shape(u, agents):
    return json.loads(json.dumps(canon(component(u, set(agents)))))


def execute_two(initial, meta, policy, limits=None):
    limits = LIMITS if limits is None else limits
    assert policy in POLICIES
    u = Universe.from_state(initial)
    original_shape = open_module_shape(u, meta["module_ids"])
    ancestry = {a: {a} if a in meta["module_ids"] else set() for a in u.agents}
    trace, rounds, events = [], [], []
    first_step = gate_step = second_step = ready_step = None
    partner_info = None
    peak = len(u.agents)
    rules = Counter()
    shape_after_gate = None
    gate_lineage = None
    second_lineage = None
    while True:
        pairs = u.active_pairs()
        if not pairs:
            status = "normal" if u.agents else "extinct"
            break
        if policy == "reverse":
            pairs.reverse()
        elif policy == "min":
            pairs = pairs[:1]
        elif policy == "max":
            pairs = pairs[-1:]
        if len(trace) + len(pairs) > limits["steps"]:
            status = "step_cap"
            break
        growth = sum({u.agents[a], u.agents[b]} == {"gamma", "delta"} for a, b in pairs)
        if len(u.agents) + 2 * growth > limits["population"]:
            status = "population_cap"
            break
        for a, b in pairs:
            index = len(trace)
            if meta["first"] in (a, b):
                first_step = index
            gate = set((a, b)) == set(meta["gate"])
            if gate:
                gate_step = index
            if meta["second"] in (a, b):
                second_step = index
                other = b if a == meta["second"] else a
                partner_info = {"agent": other, "species": u.agents[other],
                                "module_ancestors": sorted(ancestry[other]),
                                "original_module_agent": other in meta["module_ids"]}
            ancestors = ancestry[a] | ancestry[b]
            start = u.next_id
            rule = u.rewrite(a, b)
            newborn = list(range(start, u.next_id))
            for agent in newborn:
                ancestry[agent] = set(ancestors)
            rules[rule] += 1
            trace.append([a, b])
            events.append({"rule": rule, "born": newborn, "module_ancestors": sorted(ancestors)})
            if ready_step is None and any(meta["second"] in pair for pair in u.active_pairs()):
                ready_step = index
            if gate:
                live = [agent for agent in u.agents if ancestry[agent]]
                gate_lineage = live
                shape_after_gate = open_module_shape(u, live) == original_shape
            if meta["second"] in (a, b):
                second_lineage = [agent for agent in u.agents if ancestry[agent]]
            closed(u)
            peak = max(peak, len(u.agents))
        rounds.append(len(trace))
    live = sorted(agent for agent in u.agents if ancestry[agent])
    ack_a, ack_b = meta["acknowledgements"]
    return {"policy": policy, "initial": initial, "trace": trace, "rounds": rounds,
            "events": events, "final": u.state(), "status": status, "peak": peak,
            "rules": dict(rules), "first_step": first_step, "gate_step": gate_step,
            "second_step": second_step, "second_ready_step": ready_step,
            "second_partner": partner_info, "acknowledged": u.wires[ack_a, 1] == (ack_b, 1),
            "observation": observe(u, meta["labels"]), "endpoint": endpoint(u, meta["labels"]),
            "module_lineage_after_gate": gate_lineage, "module_lineage_after_second": second_lineage,
            "module_lineage_final": live,
            "original_open_shape_after_gate": shape_after_gate,
            "original_open_shape_final": open_module_shape(u, live) == original_shape}


def contrasts(cases):
    result = {}
    for kind in ("epsilon", "gamma", "delta"):
        meta = cases[kind]["meta"]
        values = []
        for run, control in zip(cases[kind]["runs"], cases["passive"]["runs"]):
            touched = run["second_partner"] is not None and bool(run["second_partner"]["module_ancestors"])
            ordered = (run["first_step"] is not None and run["gate_step"] is not None
                       and run["second_step"] is not None and run["first_step"] < run["gate_step"] < run["second_step"])
            changed = sorted(name for name in meta["spectators"] if run["observation"][name] != control["observation"][name])
            values.append({"policy": run["policy"], "sequential_module_contact": bool(touched and ordered),
                           "changed_spectators": changed,
                           "sequential_response": bool(touched and ordered and changed)})
        result[kind] = values
    return result


def run():
    previous, rows = read("g205_evidence.json"), read("g204_evidence.json")["rows"]
    cases = []
    for route_index, boundary in candidates(previous, rows):
        route = previous["routing"]["cases"][route_index]
        variants = {}
        for mode in MODES:
            u, meta = prepare_two(rows[route["row"]], route, boundary, mode)
            variants[mode] = {"meta": meta, "runs": [execute_two(u.state(), meta, policy) for policy in POLICIES]}
        cases.append({"route_index": route_index, "row": route["row"], "second_boundary": boundary,
                      "cases": variants, "contrasts": contrasts(variants)})
        if len(cases) % 100 == 0:
            print("second-input placements", len(cases), flush=True)
    from g206_controls import run_controls
    value = {"schema": "genesis-g206-v1", "limits": LIMITS, "policies": list(POLICIES), "modes": list(MODES),
             "hashes": {name: hashlib.sha256((ROOT / name).read_bytes()).hexdigest()
                        for name in ("genesis_kernel.py", "g204_evidence.json", "g205_evidence.json")},
             "placements": cases, "controls": run_controls()}
    dump("g206_evidence.json", value)
    print("placements", len(cases), flush=True)
    return value


if __name__ == "__main__":
    run()
