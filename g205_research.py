"""G-205: finite active-interface contracts in the unchanged Genesis kernel.

All graph preparation happens before the first rewrite. Execution never inserts,
reconnects, or protects agents. Observations are read-only and label sensitive.
"""
import collections
import hashlib
import json
from pathlib import Path

from genesis_kernel import ARITY, Universe
from g064_recurrence import canon, rooted
from g181_research import component
from g185_research import components

ROOT = Path(__file__).resolve().parent
LIMITS = {"steps": 256, "population": 160}
POLICIES = ("batch", "reverse", "min", "max")
KINDS = ("epsilon", "gamma", "delta")


def read(name):
    return json.loads((ROOT / name).read_text(encoding="utf-8"))


def dump(name, value):
    (ROOT / name).write_bytes((json.dumps(value, separators=(",", ":"), sort_keys=True) + "\n").encode("utf-8"))


def closed(u):
    u.validate()
    assert len(u.wires) == sum(ARITY[s] + 1 for s in u.agents.values())


def prepare(row, input_label, kind, consumer_label=None):
    """Replace a single anchor by a principal-port input; cap binary input arms.

    An optional epsilon consumer replaces one other boundary anchor. These are
    preparation operations, never execution operations. Passive is the matched
    no-stimulus control, with the original gamma anchor retained.
    """
    p = row["passive"][0]
    u = Universe.from_state(p["initial"])
    anchors = list(p["anchors"])
    assert 0 <= input_label < len(anchors)
    assert kind in KINDS + ("passive",)
    labels = [[f"b{i}", a, 1] for i, a in enumerate(anchors) if i != input_label and i != consumer_label]
    module_ids = sorted(set(u.agents) - set(anchors))

    def replace(a, species):
        inside = u.wires[a, 1]
        for port in range(3):
            other = u.wires.pop((a, port), None)
            if other is not None:
                u.wires.pop(other, None)
        u.agents[a] = species
        u.connect(inside, (a, 0))
        if species != "epsilon":
            for port in (1, 2):
                cap = u.new_agent("gamma")
                u.connect((cap, 0), (cap, 2))
                u.connect((a, port), (cap, 1))
                labels.append([f"input_aux{port}", cap, 1])

    stimulus = anchors[input_label]
    if kind == "passive":
        labels.append(["inactive_input", stimulus, 1])
    else:
        replace(stimulus, kind)
    consumer = None
    if consumer_label is not None:
        assert consumer_label != input_label and 0 <= consumer_label < len(anchors)
        consumer = anchors[consumer_label]
        replace(consumer, "epsilon")
    closed(u)
    return u, {"labels": labels, "module_ids": module_ids,
               "stimulus": stimulus, "consumer": consumer,
               "initially_ready": any(stimulus in pair for pair in u.active_pairs())}


def endpoint(u, labels):
    """Exact port/species graph modulo IDs, with every inert label fixed."""
    lookup = {a: name for name, a, _ in labels}
    out = []
    for ids in components(u):
        tagged = sorted((lookup[a], a) for a in ids if a in lookup)
        if tagged:
            code, order = rooted(u, tagged[0][1])
            out.append([code, [[name, order.index(a)] for name, a in tagged]])
        else:
            out.append([canon(component(u, ids)), []])
    return json.loads(json.dumps(sorted(out, key=repr)))


def observe(u, labels):
    lookup = {a: name for name, a, _ in labels}
    result = {}
    for name, a, port in labels:
        assert a in u.agents and u.wires[a, 0] == (a, 2)
        b, q = u.wires[a, port]
        result[name] = ["label", lookup[b]] if b in lookup else ["agent", u.agents[b], q]
    return result


def execute(initial, meta, policy="batch", limits=None):
    limits = dict(LIMITS if limits is None else limits)
    assert policy in POLICIES
    u = Universe.from_state(initial)
    trace, rounds = [], []
    accepted = consumer_step = None
    peak = len(u.agents)
    rules = collections.Counter()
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
        # Conservative complete-batch bound, identical for both batch orders.
        growth = sum({u.agents[a], u.agents[b]} == {"gamma", "delta"} for a, b in pairs)
        if len(u.agents) + 2 * growth > limits["population"]:
            status = "population_cap"
            break
        for a, b in pairs:
            if meta["stimulus"] in (a, b):
                accepted = len(trace)
            if meta["consumer"] in (a, b):
                consumer_step = len(trace)
            rules[u.rewrite(a, b)] += 1
            trace.append([a, b])
            closed(u)
            peak = max(peak, len(u.agents))
        rounds.append(len(trace))
    return {"policy": policy, "initial": initial, "trace": trace, "rounds": rounds,
            "final": u.state(), "status": status, "accepted_step": accepted,
            "consumer_step": consumer_step, "peak": peak, "rules": dict(rules),
            "observation": observe(u, meta["labels"]), "endpoint": endpoint(u, meta["labels"]),
            "module_survivors": sorted(set(meta["module_ids"]) & set(u.agents))}


def baseline(row, input_label):
    p = row["passive"][0]
    labels = [[f"b{i}", a, 1] for i, a in enumerate(p["anchors"]) if i != input_label]
    return observe(Universe.from_state(p["final"]), labels)


def contract(row, input_label, run):
    before = baseline(row, input_label)
    after = run["observation"]
    changed = sorted(k for k in before if before[k] != after[k])
    pairs = sorted([a, value[1]] for a, value in after.items() if value[0] == "label" and a < value[1])
    return {"input_consumed": run["accepted_step"] is not None,
            "changed_spectators": changed, "label_pairs": pairs,
            "quiescent": run["status"] in ("normal", "extinct")}


def run():
    source = read("g204_evidence.json")
    trials = []
    for row_index, row in enumerate(source["rows"]):
        for label in range(len(row["passive"][0]["anchors"])):
            for kind in KINDS:
                u, meta = prepare(row, label, kind)
                runs = [execute(u.state(), meta, policy) for policy in POLICIES]
                trials.append({"row": row_index, "input": label, "kind": kind, "meta": meta,
                               "runs": runs, "contract": contract(row, label, runs[0])})
        if (row_index + 1) % 10 == 0:
            print("single-port occurrences", row_index + 1, flush=True)
    # Exhaustive within the declared screen: epsilon-responsive original spectator
    # labels only. Install consumer before any rewrite, and compare input on/off.
    consumers = []
    for trial in trials:
        if trial["kind"] != "epsilon":
            continue
        row = source["rows"][trial["row"]]
        for output in trial["contract"]["changed_spectators"]:
            label = int(output[1:])
            cases = {}
            for kind in ("epsilon", "passive"):
                u, meta = prepare(row, trial["input"], kind, label)
                cases[kind] = {"meta": meta, "runs": [execute(u.state(), meta, policy) for policy in POLICIES]}
            consumers.append({"row": trial["row"], "input": trial["input"], "output": label, "cases": cases})
    from g205_controls import run_controls
    from g205_routing import run_routing
    result = {"schema": "genesis-g205-v1", "source_sha256": hashlib.sha256((ROOT / "g204_evidence.json").read_bytes()).hexdigest(),
              "kernel_sha256": hashlib.sha256((ROOT / "genesis_kernel.py").read_bytes()).hexdigest(),
              "limits": LIMITS, "policies": list(POLICIES), "kinds": list(KINDS),
              "trials": trials, "consumers": consumers, "controls": run_controls(),
              "routing": run_routing(trials, source["rows"])}
    dump("g205_evidence.json", result)
    print("trials", len(trials), "consumer comparisons", len(consumers), flush=True)
    return result


if __name__ == "__main__":
    run()
