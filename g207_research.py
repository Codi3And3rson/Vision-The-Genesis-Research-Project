"""G-207: exact same-interface restoration and native two-input reuse.

Continuation inputs supply material. No future module copies or active support
banks are prepared. All named spectator boundaries must retain their roles.
"""
from collections import Counter
import hashlib
import json

from genesis_kernel import Universe
from g064_recurrence import canon
from g181_research import component
from g205_research import ROOT, POLICIES, closed, endpoint, read
from g207_interface import make_template, match_interface

LIMITS = {"steps": 256, "population": 160}
STAGES = ("raw", "normalized")
KINDS = ("gamma", "delta")


def dump(name, value):
    (ROOT / name).write_bytes((json.dumps(value, sort_keys=True, separators=(",", ":")) + "\n").encode("utf-8"))


def base_for(row, stage):
    p = row["passive"][0]
    return Universe.from_state(p["initial" if stage == "raw" else "final"]), p["anchors"]


def loop_base():
    u = Universe(capacity=20000, fuel=100000)
    core, boundary = u.new_agent("gamma"), u.new_agent("gamma")
    u.connect((core, 1), (core, 2))
    u.connect((boundary, 0), (boundary, 2))
    u.connect((core, 0), (boundary, 1))
    return u, [boundary]


def prepare_queue(base, anchors, label, kind, arm, blocked=False):
    assert kind in KINDS and arm in (1, 2)
    u = Universe.from_state(base.state())
    module = sorted(set(u.agents) - set(anchors))
    slots = {"input" if i == label else f"b{i}": u.wires[a, 1] for i, a in enumerate(anchors)}
    template = make_template(u, module, slots)
    first = anchors[label]
    peer = u.wires[first, 1]
    for port in range(3):
        other = u.wires.pop((first, port), None)
        if other is not None:
            u.wires.pop(other, None)
    u.agents[first] = kind
    labels = [[f"b{i}", a, 1] for i, a in enumerate(anchors) if i != label]

    def anchor(name):
        a = u.new_agent("gamma")
        u.connect((a, 0), (a, 2))
        labels.append([name, a, 1])
        return a

    second = u.new_agent(kind)
    tail, out1, out2 = anchor("tail"), anchor("out1"), anchor("out2")
    u.connect((first, arm), (second, 0))
    u.connect((first, 3 - arm), (out1, 1))
    u.connect((second, arm), (tail, 1))
    u.connect((second, 3 - arm), (out2, 1))
    if blocked:
        a, b = anchor("blocked_module"), anchor("blocked_input")
        u.connect(peer, (a, 1))
        u.connect((first, 0), (b, 1))
    else:
        u.connect(peer, (first, 0))
    meta = {"module_ids": module, "template": template, "first": first, "second": second,
            "tail": tail, "outputs": [out1, out2], "kind": kind, "arm": arm,
            "blocked": blocked, "labels": labels,
            "context_ids": sorted(set(u.agents) - set(module)),
            "spectators": {f"b{i}": [a, 1] for i, a in enumerate(anchors) if i != label}}
    closed(u)
    return u, meta


def interface_map(u, meta, phase):
    target = (meta["first"], 0) if phase == 0 else (meta["second"], 0) if phase == 1 else (meta["tail"], 1)
    return match_interface(meta["template"], u, {**meta["spectators"], "input": target}, meta["context_ids"])


def reachable(u, root):
    seen, todo = {root}, [root]
    for agent in todo:
        for (a, _), (b, _) in u.wires.items():
            if a == agent and b not in seen:
                seen.add(b)
                todo.append(b)
    return seen


def restoration_record(u, meta, mapping, completed, after, initial_next):
    """Account for the complete live graph; do not discard unexplained material."""
    body = set(mapping.values())
    context = set(meta["context_ids"]) & set(u.agents)
    accounted = body | context
    output_agents, output_codes = set(), []
    output_valid = True
    for anchor in meta["outputs"][:completed]:
        ids = reachable(u, anchor) - {anchor}
        if not ids or ids & (body | context | output_agents) or any(a < initial_next for a in ids):
            output_valid = False
        output_agents |= ids
        output_codes.append(json.loads(json.dumps(canon(component(u, ids)))))
    accounted |= output_agents
    return {"after": after, "mapping": sorted([a, b] for a, b in mapping.items()),
            "original_survivors_in_body": sorted(body & set(meta["module_ids"])),
            "original_module_outside_body": sorted((set(meta["module_ids"]) & set(u.agents)) - body),
            "full_turnover": not body & set(meta["module_ids"]),
            "output_agents": sorted(output_agents), "output_codes": output_codes,
            "outputs_native_and_separate": output_valid,
            "unaccounted_agents": sorted(set(u.agents) - accounted)}


def execute(initial, meta, policy, limits=None):
    limits = LIMITS if limits is None else limits
    assert policy in POLICIES
    u = Universe.from_state(initial)
    trace, events, rounds, restorations, premature = [], [], [], [], []
    first_step = second_step = None
    before_second = None
    original_spent_after_second, support_spent = set(), set()
    peak = len(u.agents)
    originals = set(meta["module_ids"])
    support = set(meta["context_ids"]) - {meta["first"], meta["second"]}
    initial_match = interface_map(u, meta, 0)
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
        expanding = sum({u.agents[a], u.agents[b]} == {"gamma", "delta"} for a, b in pairs)
        if len(u.agents) + 2 * expanding > limits["population"]:
            status = "population_cap"
            break
        for pair in pairs:
            index = len(trace)
            if meta["first"] in pair:
                first_step = index
            if meta["second"] in pair:
                second_step = index
                m = interface_map(u, meta, 1)
                if m is not None:
                    before_second = restoration_record(u, meta, m, 1, index, initial["next_id"])
            if second_step is not None:
                original_spent_after_second.update(set(pair) & originals)
            support_spent.update(set(pair) & support)
            start = u.next_id
            rule = u.rewrite(*pair)
            trace.append(list(pair))
            events.append({"rule": rule, "born": list(range(start, u.next_id)),
                           "original_module_consumed": sorted(set(pair) & originals)})
            closed(u)
            peak = max(peak, len(u.agents))
            if first_step is not None and second_step is None:
                m = interface_map(u, meta, 1)
                if m is not None:
                    restorations.append(restoration_record(u, meta, m, 1, len(trace), initial["next_id"]))
                if any(meta["second"] in p for p in u.active_pairs()) and m is None:
                    premature.append(len(trace))
        rounds.append(len(trace))
    final_map = interface_map(u, meta, 2)
    final_restore = None if final_map is None else restoration_record(u, meta, final_map, 2, len(trace), initial["next_id"])

    def clean(record):
        return (record is not None and not record["original_module_outside_body"]
                and not record["unaccounted_agents"] and record["outputs_native_and_separate"])

    reuse = (initial_match is not None and first_step is not None and second_step is not None and first_step < second_step
             and clean(before_second) and clean(final_restore) and not original_spent_after_second
             and not support_spent and status == "normal"
             and before_second["output_codes"][0] == final_restore["output_codes"][0]
             and final_restore["output_codes"][0] == final_restore["output_codes"][1])
    return {"policy": policy, "initial": initial, "trace": trace, "events": events, "rounds": rounds,
            "final": u.state(), "status": status, "peak": peak,
            "initial_interface_matches": initial_match is not None,
            "first_step": first_step, "second_step": second_step,
            "restorations_before_second": restorations, "before_second": before_second,
            "premature_second_enabled_after": premature, "final_restoration": final_restore,
            "unused_originals_spent_after_second": sorted(original_spent_after_second),
            "prepared_support_consumed": sorted(support_spent),
            "same_interface_reuse": bool(reuse),
            "causally_ready_reuse": bool(reuse and not premature),
            "endpoint": endpoint(u, meta["labels"])}


def run():
    rows = read("g204_evidence.json")["rows"]
    trials = []
    for stage in STAGES:
        for row_index, row in enumerate(rows):
            base, anchors = base_for(row, stage)
            for label in range(len(anchors)):
                for kind in KINDS:
                    for arm in (1, 2):
                        u, meta = prepare_queue(base, anchors, label, kind, arm)
                        trials.append({"stage": stage, "row": row_index, "input": label,
                                       "kind": kind, "arm": arm, "meta": meta,
                                       "runs": [execute(u.state(), meta, p) for p in POLICIES]})
            if (row_index + 1) % 20 == 0:
                print(stage, "occurrences", row_index + 1, flush=True)
    loop = []
    for kind, blocked in (("gamma", False), ("delta", False), ("delta", True)):
        for arm in (1, 2):
            base, anchors = loop_base()
            u, meta = prepare_queue(base, anchors, 0, kind, arm, blocked)
            loop.append({"kind": kind, "arm": arm, "blocked": blocked, "meta": meta,
                         "runs": [execute(u.state(), meta, p) for p in POLICIES]})
    from g207_controls import run_controls
    z = {"schema": "genesis-g207-v1", "limits": LIMITS, "policies": list(POLICIES),
         "stages": list(STAGES), "kinds": list(KINDS),
         "source_hashes": {name: hashlib.sha256((ROOT / name).read_bytes()).hexdigest()
                           for name in ("genesis_kernel.py", "g204_evidence.json", "g064_results.json")},
         "trials": trials, "loop_controls": loop, "controls": run_controls()}
    dump("g207_evidence.json", z)
    print("same-interface contexts", len(trials), flush=True)
    return z


if __name__ == "__main__":
    run()
