"""G-208 hypothesis probe: does one native readiness gate renew its support?

This is a small falsifiable experiment, not a new verification framework.
All native choices are explored for three closed graphs with two inputs.
"""
import hashlib
import json
from pathlib import Path

import genesis_kernel
from genesis_kernel import ARITY, Universe

ROOT = Path(__file__).resolve().parent
KERNEL_HASH = "67ae1afcbac32ca8d6422c95c331dfda5bba367cda8d6d4cfd2b85b9cec1ace2"


def closed(u):
    u.validate()
    assert len(u.wires) == sum(ARITY[s] + 1 for s in u.agents.values())


def build(design):
    assert design in ("ungated", "single_ready_gate", "blocked_ready_gate", "recycle_gate_delta")
    u = Universe(capacity=64, fuel=64)
    core = u.new_agent("gamma")
    first, second = u.new_agent("delta"), u.new_agent("delta")
    u.connect((core, 1), (core, 2))
    anchors = {}

    def cap(name, peer):
        a = u.new_agent("gamma")
        u.connect((a, 0), (a, 2))
        u.connect((a, 1), peer)
        anchors[name] = a
        return a

    support, gate = [], []
    if design == "ungated":
        u.connect((first, 2), (second, 0))
        cap("first_output", (first, 1))
    else:
        collector, ga, gb = [u.new_agent("gamma") for _ in range(3)]
        if design == "recycle_gate_delta":
            u.agents[gb] = "delta"
        support, gate = [collector, ga, gb], [ga, gb]
        u.connect((first, 1), (collector, 0))
        u.connect((first, 2), (ga, 1))
        u.connect((collector, 1), (ga, 0))
        u.connect((collector, 2), (gb, 0))
        u.connect((gb, 2), (second, 0))
        cap("ack_a", (ga, 2))
        cap("ack_b", (gb, 1))
    cap("second_output", (second, 1))
    cap("tail", (second, 2))
    if design == "blocked_ready_gate":
        cap("blocked_core", (core, 0))
        cap("blocked_input", (first, 0))
    else:
        u.connect((core, 0), (first, 0))
    closed(u)
    roles = {"core": core, "inputs": [first, second], "support": support,
             "gate": gate, "anchors": anchors, "full_module": [core] + support}
    return u, roles


def second_observation(u, roles):
    first, second = roles["inputs"]
    pair = next((pair for pair in u.active_pairs() if second in pair), None)
    if pair is None:
        return None
    partner = next(a for a in pair if a != second)
    context = set(roles["inputs"]) | set(roles["anchors"].values())
    # Deliberately generous: every live non-context agent may count toward the
    # candidate module. A deficit even under this bound rules out a full copy.
    possible_module = sorted(set(u.agents) - context)
    full_size = len(roles["full_module"])
    ready = u.agents[partner] == "gamma" and u.wires.get((partner, 1)) == (partner, 2)
    return {"pair": list(pair), "partner": partner, "core_loop_ready": ready,
            "candidate_module_agents": possible_module,
            "required_full_module_agents": full_size,
            "full_module_agent_deficit": max(0, full_size - len(possible_module)),
            "original_support_alive": sorted(set(roles["support"]) & set(u.agents)),
            "first_input_consumed": first not in u.agents}


def summarize_path(initial, roles, trace):
    u = Universe.from_state(initial)
    events, enabled = [], []
    first_step = second_step = gate_step = None
    selected_ready = None
    total_born = total_consumed = 0
    peak = len(u.agents)
    for index, pair in enumerate(trace):
        assert tuple(pair) in u.active_pairs()
        if roles["inputs"][0] in pair:
            first_step = index
        if roles["gate"] and set(pair) == set(roles["gate"]):
            gate_step = index
        if roles["inputs"][1] in pair:
            second_step = index
            selected_ready = second_observation(u, roles)["core_loop_ready"]
        before = set(u.agents)
        rule = u.rewrite(*pair)
        born, consumed = sorted(set(u.agents) - before), sorted(before - set(u.agents))
        events.append({"pair": pair, "rule": rule, "born": born, "consumed": consumed})
        total_born += len(born)
        total_consumed += len(consumed)
        peak = max(peak, len(u.agents))
        closed(u)
        observed = second_observation(u, roles)
        if observed is not None:
            enabled.append({"after": index + 1, **observed})
    assert not u.active_pairs()
    originals = {a for a, _ in initial["agents"]}
    context = set(roles["inputs"]) | set(roles["anchors"].values())
    candidate_final = sorted(set(u.agents) - context)
    ack = None if not roles["gate"] else u.wires[roles["anchors"]["ack_a"], 1] == (roles["anchors"]["ack_b"], 1)
    return {"trace": trace, "events": events, "final": u.state(),
            "first_step": first_step, "gate_step": gate_step, "second_step": second_step,
            "second_selected_core_ready": selected_ready,
            "second_enabled_observations": enabled,
            "all_second_enabled_states_core_ready": bool(enabled) and all(e["core_loop_ready"] for e in enabled),
            "first_acknowledged": ack,
            "ledger": {"initial_agents": len(initial["agents"]), "births": total_born,
                       "consumptions": total_consumed, "final_agents": len(u.agents), "peak_agents": peak,
                       "original_module_survivors": sorted(set(roles["full_module"]) & set(u.agents)),
                       "original_support_consumed": sorted(set(roles["support"]) - set(u.agents)),
                       "native_survivors": sorted(set(u.agents) - originals),
                       "final_candidate_module_agents": candidate_final,
                       "final_full_module_agent_deficit": max(0, len(roles["full_module"]) - len(candidate_final))}}


def explore(design):
    source, roles = build(design)
    initial = source.state()
    paths, visited_prefixes = [], 0

    def visit(u, trace):
        nonlocal visited_prefixes
        visited_prefixes += 1
        assert visited_prefixes <= 128 and len(trace) <= 12, "Probe exceeded its declared small bound"
        pairs = u.active_pairs()
        if not pairs:
            paths.append(summarize_path(initial, roles, trace))
            return
        for pair in pairs:
            child = Universe.from_state(u.state())
            child.rewrite(*pair)
            closed(child)
            visit(child, trace + [list(pair)])

    visit(source, [])
    return {"design": design, "initial": initial, "roles": roles,
            "visited_prefixes": visited_prefixes, "paths": paths}


def recycling_counterexample():
    """One bounded native prefix tests the proposed gamma/delta gate repair."""
    u, roles = build("recycle_gate_delta")
    initial = u.state()
    events = []
    for index in range(12):
        pairs = u.active_pairs()
        if not pairs:
            break
        pair = pairs[0]
        before = set(u.agents)
        rule = u.rewrite(*pair)
        closed(u)
        events.append({"pair": list(pair), "rule": rule,
                       "born": sorted(set(u.agents) - before),
                       "consumed": sorted(before - set(u.agents))})
        observation = second_observation(u, roles)
        if observation is not None and not observation["core_loop_ready"]:
            return {"design": "recycle_gate_delta", "initial": initial, "roles": roles,
                    "events": events, "state": u.state(), "after": index + 1,
                    "second_enabled_observation": observation,
                    "stopped_at": "first premature second-input enabled state",
                    "readiness_repair_falsified": True,
                    "full_module_restoration_certified": False}
    raise AssertionError("Expected small readiness counterexample did not appear")


def run():
    actual = hashlib.sha256(Path(genesis_kernel.__file__).read_bytes()).hexdigest()
    assert actual == KERNEL_HASH
    cases = [explore(name) for name in ("ungated", "single_ready_gate", "blocked_ready_gate")]
    repair = recycling_counterexample()
    ready = all(p["all_second_enabled_states_core_ready"] for p in cases[1]["paths"])
    deficit = all(p["second_enabled_observations"][0]["full_module_agent_deficit"] > 0 for p in cases[1]["paths"])
    result = {
        "schema": "genesis-g208-readiness-probe-v1", "kernel_sha256": actual,
        "hypothesis": "One native readiness gate both protects the next input and renews the entire four-agent core/collector/gate module without a future gate bank.",
        "method": "Three closed prepared graphs, two simple delta inputs, all enabled-pair choices through terminal state; at most 12 events and 128 prefixes per design; no graph edits within any native trace.",
        "cases": cases, "repair_counterexample": repair,
        "protocol_limitation": "The first delta auxiliaries attach to the initial collector/gate; the second is a plain delta with passive output/tail endpoints. This is a readiness and support-material probe, not an equal-packet two-cycle restoration protocol. Zero agent deficit would not certify restoration.",
        "summary": {"terminal_paths": sum(len(c["paths"]) for c in cases),
                    "native_trace_events": sum(len(p["trace"]) for c in cases for p in c["paths"]),
                    "protected_paths": len(cases[1]["paths"]),
                    "protected_ready_paths": sum(p["all_second_enabled_states_core_ready"] for p in cases[1]["paths"]),
                    "protected_full_module_deficit_at_release": sorted({p["second_enabled_observations"][0]["full_module_agent_deficit"] for p in cases[1]["paths"]}),
                    "protected_final_full_module_deficit": sorted({p["ledger"]["final_full_module_agent_deficit"] for p in cases[1]["paths"]}),
                    "readiness_hypothesis_supported": ready,
                    "whole_support_renewal_falsified_for_this_graph": deficit,
                    "repair_prefix_events": len(repair["events"]),
                    "recycling_gate_readiness_repair_falsified": repair["readiness_repair_falsified"]},
    }
    (ROOT / "g208_probe.json").write_bytes((json.dumps(result, sort_keys=True, indent=2) + "\n").encode("utf-8"))
    return result


if __name__ == "__main__":
    print(json.dumps(run()["summary"], indent=2))
