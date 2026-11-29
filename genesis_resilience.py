"""GENESIS G-003: controlled perturbation and finite-horizon resilience research.

NO NEW PHYSICS. A perturbation is an experimenter's one-time INTERVENTION,
not a natural interaction rule. There are no agents that choose to repair.

Compares an injured copy to an undisturbed control from the SAME checkpoint,
including random and ID-based schedulers. An observed trajectory re-entry is
not proof of active repair, metabolism, life or indefinite survival.
"""
from __future__ import annotations

import argparse
import json
import random
from collections import Counter
from pathlib import Path
from typing import Any

from genesis_explorer import canonical_structure, random_net, observed_period
from genesis_kernel import Universe, UniverseArchive, canonical, digest


def clone(world: Universe) -> Universe:
    return Universe.from_state(world.state())


def advance(world: Universe, scheduler: str = "min", rng: random.Random | None = None) -> dict | None:
    """Use the SAME kernel rewrite, choosing only which existing active pair goes first."""
    pairs = world.active_pairs()
    if not pairs:
        return None
    if scheduler == "min":
        pair = pairs[0]
    elif scheduler == "max":
        pair = pairs[-1]
    elif scheduler == "random":
        if rng is None:
            raise ValueError("random scheduler needs seeded random number generator")
        pair = rng.choice(pairs)
    else:
        raise ValueError("Unknown scheduler")
    rule = world.rewrite(*pair)
    return {"action": "rewrite", "pair": list(pair), "rule": rule}


def checkpoint(seed: int, tick: int, *, capacity: int, fuel: int) -> Universe:
    if tick < 0:
        raise ValueError("checkpoint tick must be nonnegative")
    world = random_net(seed, n_agents=6, capacity=capacity, fuel=fuel)
    for step in range(tick):
        if advance(world) is None:
            raise ValueError(f"Seed {seed} reaches normal form before checkpoint {tick} (step {step})")
    return world


def unique_edges(world: Universe) -> list[tuple[tuple[int, int], tuple[int, int]]]:
    return sorted((a, b) for a, b in world.wires.items() if a < b)


def interventions(world: Universe, max_swaps: int = 12, sample_seed: int = 0) -> list[dict[str, Any]]:
    """Enumerate every simple node removal, wire disconnection and arity-preserving
    symbol flip; sample bounded wire-endpoint swaps, chosen independently of outcomes.
    """
    if max_swaps < 0:
        raise ValueError("max_swaps must be nonnegative")
    pool: list[dict[str, Any]] = []
    for node in sorted(world.agents):
        pool.append({"kind": "remove_node", "node": node})
        if world.agents[node] in ("gamma", "delta"):
            pool.append({"kind": "flip_symbol", "node": node})
    edges = unique_edges(world)
    for a, b in edges:
        pool.append({"kind": "disconnect", "ports": [list(a), list(b)]})
    swaps = []
    for idx, (a, b) in enumerate(edges):
        for c, d in edges[idx + 1:]:
            for cross in (0, 1):
                swaps.append({"kind": "swap_wires", "old": [[list(a), list(b)], [list(c), list(d)]], "cross": cross})
    rng = random.Random(sample_seed)
    rng.shuffle(swaps)
    pool.extend(swaps[:max_swaps])
    return pool


def apply_intervention(source: Universe, event: dict[str, Any]) -> Universe:
    """External *experimental* editing of a cloned graph. Not a lawful rewrite."""
    u = clone(source)
    kind = event.get("kind")
    if kind == "remove_node":
        node = int(event["node"])
        if node not in u.agents:
            raise ValueError("Node not present")
        for port in range(3):
            end = (node, port)
            other = u.wires.pop(end, None)
            if other is not None:
                u.wires.pop(other)
        del u.agents[node]
    elif kind == "flip_symbol":
        node = int(event["node"])
        if node not in u.agents:
            raise ValueError("Node not present")
        symbol = u.agents[node]
        if symbol not in ("gamma", "delta"):
            raise ValueError("Cannot flip symbol with different port arity")
        u.agents[node] = "gamma" if symbol == "delta" else "delta"
    elif kind == "disconnect":
        a, b = (tuple(x) for x in event["ports"])
        if u.wires.get(a) != b:
            raise ValueError("Wire does not exist")
        u.wires.pop(a)
        u.wires.pop(b)
    elif kind == "swap_wires":
        (a, b), (c, d) = [(tuple(x), tuple(y)) for x, y in event["old"]]
        if len({a, b, c, d}) != 4:
            raise ValueError("Swap endpoints must be distinct")
        if u.wires.get(a) != b or u.wires.get(c) != d:
            raise ValueError("Original wires not present")
        if event["cross"] == 0:
            new = ((a, c), (b, d))
        elif event["cross"] == 1:
            new = ((a, d), (b, c))
        else:
            raise ValueError("Invalid cross selector")
        for p in (a, b, c, d):
            u.wires.pop(p)
        for x, y in new:
            u.connect(x, y)
    else:
        raise ValueError(f"Unsupported intervention: {kind}")
    u.validate()
    return u


def trace(world: Universe, horizon: int, scheduler: str, schedule_seed: int,
          archive: UniverseArchive | None = None, name: str | None = None) -> dict[str, Any]:
    if horizon < 1:
        raise ValueError("horizon must be positive")
    u = clone(world)
    rng = random.Random(schedule_seed)
    if archive is not None:
        if name is None:
            raise ValueError("archive needs world name")
        archive.initialize(name, u)
    signatures = [canonical_structure(u)]
    counts = [len(u.agents)]
    activity = [len(u.active_pairs())]
    rules: Counter[str] = Counter()
    stop = "horizon_active"
    for _ in range(horizon):
        if not u.active_pairs():
            stop = "normal_form"
            break
        if u.fuel <= 0:
            stop = "fuel_exhausted"
            break
        try:
            event = advance(u, scheduler, rng)
        except RuntimeError as exc:
            if "capacity" in str(exc) or "slots" in str(exc):
                stop = "capacity_limited"
                break
            raise
        assert event is not None
        if archive is not None:
            archive.commit_step(name, u, event)
        rules[event["rule"]] += 1
        signatures.append(canonical_structure(u))
        counts.append(len(u.agents))
        activity.append(len(u.active_pairs()))
    else:
        if not u.active_pairs():
            stop = "normal_form"
        elif u.fuel <= 0:
            stop = "fuel_exhausted"
    return {
        "steps": len(signatures) - 1,
        "stop": stop,
        "final_active": activity[-1],
        "initial_agents": counts[0],
        "min_agents": min(counts),
        "max_agents": max(counts),
        "final_agents": counts[-1],
        "observed_suffix_period": observed_period(signatures),
        "rule_counts": dict(sorted(rules.items())),
        "final_state_hash": digest(u.state()),
        "signatures": signatures,
        "counts": counts,
        "activity": activity,
    }


def longest_reentry(control: list[str | None], injured: list[str | None], minimum: int = 12) -> dict[str, int] | None:
    """Return the longest observed contiguous structural sequence shared by
    control and injured AFTER the perturbation. Never proves future stability.

    A match at index zero is not a recovery. The injured initial graph must
    differ from the control initial graph, which caller enforces.
    """
    longest = (0, None, None)
    for i in range(1, len(injured)):
        if injured[i] is None:
            continue
        for j in range(len(control)):
            length = 0
            while (i + length < len(injured) and j + length < len(control)
                   and injured[i + length] is not None
                   and injured[i + length] == control[j + length]):
                length += 1
            if length > longest[0]:
                longest = (length, i, j)
    if longest[0] >= minimum:
        return {"matched_steps": longest[0], "injured_start": longest[1], "control_start": longest[2]}
    return None


def public_trace_summary(t: dict[str, Any]) -> dict[str, Any]:
    return {k: v for k, v in t.items() if k not in {"signatures", "counts", "activity"}}


def classify(control: dict, injured: dict, prior_changed: bool, reentry: dict | None) -> str:
    if not prior_changed:
        return "unchanged_intervention"
    if reentry:
        return "structural_trajectory_reentry"
    if injured["stop"] == "normal_form":
        return "normal_form_after_disturbance"
    if injured["stop"] == "capacity_limited":
        return "capacity_limited_after_disturbance"
    if injured["stop"] == "fuel_exhausted":
        return "fuel_exhausted_after_disturbance"
    if (injured["stop"] == "horizon_active" and
            injured["max_agents"] <= max(8, 2 * control["max_agents"]) and
            injured["observed_suffix_period"] is not None):
        return "bounded_recurrent_but_distinct"
    return "other_active_at_horizon"


def experiment(args: argparse.Namespace) -> dict[str, Any]:
    for path in (args.report, args.db):
        if Path(path).exists():
            raise FileExistsError(f"Refusing to overwrite existing experiment artifact: {path}")
    if args.horizon < 16 or args.fuel <= args.horizon + max(args.checkpoints):
        raise ValueError("Horizon must be >=16 and fuel must exceed checkpoint+horizon")
    if args.capacity < 8:
        raise ValueError("Capacity must be >=8")
    schedules = [("min", 0), ("max", 0)] + [("random", k) for k in range(args.random_schedules)]
    if not schedules:
        raise ValueError("Provide a schedule")
    rows: list[dict[str, Any]] = []
    aggregate: Counter[str] = Counter()
    chosen: dict[str, Any] | None = None
    for seed in args.seeds:
        for cp in args.checkpoints:
            source = checkpoint(seed, cp, capacity=args.capacity, fuel=args.fuel)
            cases = interventions(source, args.max_swaps, sample_seed=seed * 1009 + cp)
            for sch, schedule_seed in schedules:
                control = trace(source, args.horizon, sch, schedule_seed)
                control_summary = public_trace_summary(control)
                for case in cases:
                    injured_world = apply_intervention(source, case)
                    prior_changed = canonical_structure(source) != canonical_structure(injured_world)
                    if not prior_changed:
                        aggregate["structural_noop_skipped"] += 1
                        continue
                    injured = trace(injured_world, args.horizon, sch, schedule_seed)
                    reentry = longest_reentry(control["signatures"], injured["signatures"])
                    result = classify(control, injured, prior_changed, reentry)
                    aggregate[result] += 1
                    row = {
                        "seed": seed,
                        "checkpoint_tick": cp,
                        "scheduler": sch,
                        "scheduler_seed": schedule_seed,
                        "intervention": case,
                        "intervention_kind": case["kind"],
                        "parent_state_hash": digest(source.state()),
                        "branch_initial_state_hash": digest(injured_world.state()),
                        "control": control_summary,
                        "injured": public_trace_summary(injured),
                        "reentry": reentry,
                        "classification": result,
                    }
                    rows.append(row)
                    # Archive first trajectory re-entry, otherwise first active
                    # bounded recurrence, otherwise the first perturbation.
                    priority = (int(reentry is not None),
                                int(result == "bounded_recurrent_but_distinct"),
                                int(injured["final_active"] > 0),
                                -injured["max_agents"])
                    if chosen is None or priority > chosen["_priority"]:
                        chosen = {**row, "_priority": priority}
    if not rows:
        raise RuntimeError("No valid disturbances found")
    assert chosen is not None
    chosen.pop("_priority")
    parent = checkpoint(chosen["seed"], chosen["checkpoint_tick"],
                        capacity=args.capacity, fuel=args.fuel)
    altered = apply_intervention(parent, chosen["intervention"])
    if digest(parent.state()) != chosen["parent_state_hash"] or digest(altered.state()) != chosen["branch_initial_state_hash"]:
        raise AssertionError("Witness did not reproduce initial states")
    with UniverseArchive(args.db) as archive:
        cw = trace(parent, args.horizon, chosen["scheduler"], chosen["scheduler_seed"], archive, "control")
        iw = trace(altered, args.horizon, chosen["scheduler"], chosen["scheduler_seed"], archive, "disturbed")
        if cw["final_state_hash"] != chosen["control"]["final_state_hash"]:
            raise AssertionError("Control failed to reproduce")
        if iw["final_state_hash"] != chosen["injured"]["final_state_hash"]:
            raise AssertionError("Disturbed trajectory failed to reproduce")
        verified = {name: archive.verify(name) for name in ("control", "disturbed")}
    witness = {
        "selection": chosen,
        "provenance": {
            "parent_state": parent.state(),
            "intervention": chosen["intervention"],
            "disturbed_initial_state": altered.state(),
            "external_edit_not_universe_physics": True,
        },
        "archive": args.db,
        "replay_verification": verified,
    }
    report = {
        "experiment": "GENESIS G-003 / Seed 0.3: controlled-disturbance screening",
        "physics": "UNCHANGED gamma/delta/epsilon interaction combinators, 6 rewrite rules",
        "candidate_origin": "Selected via external Seed 0.2 seeded search, NOT spontaneous organisms",
        "protocol": "Single external intervention at a checkpoint, thereafter ONLY lawful original rewrites",
        "parameters": {
            "seeds": args.seeds, "checkpoints": args.checkpoints,
            "horizon": args.horizon, "capacity": args.capacity,
            "fuel": args.fuel, "max_swaps": args.max_swaps,
            "random_schedules": args.random_schedules,
            "structural_reentry_minimum": 12,
        },
        "summary": dict(sorted(aggregate.items())),
        "screened_trials": len(rows),
        "rows": rows,
        "witness": witness,
        "limitations": [
            "The graph perturbations are external experiments, not new natural laws.",
            "Re-entry means only an observed finite structural sequence matching an undisturbed trajectory.",
            "A structure returning to a baseline shape does NOT prove agency, damage detection, active repair or homeostasis.",
            "A continued periodic graph is NOT an organism; no boundary, metabolism or hereditary reproduction was established.",
            "Minimum-ID and maximum-ID scheduling are artificial tie-breakers; random scheduling probes sensitivity.",
            "The reported set is finite: six-node candidates, single-edit perturbations, finite trajectories.",
            "Initial conditions are externally generated; no origin of life has been demonstrated.",
        ],
    }
    Path(args.report).write_text(json.dumps(report, indent=2, sort_keys=True), encoding="utf-8")
    return report


def verify(db_path: str, report_path: str) -> dict[str, Any]:
    report = json.loads(Path(report_path).read_text(encoding="utf-8"))
    w = report["witness"]
    item = w["selection"]
    params = report["parameters"]
    parent = checkpoint(item["seed"], item["checkpoint_tick"],
                        capacity=params["capacity"], fuel=params["fuel"])
    altered = apply_intervention(parent, w["provenance"]["intervention"])
    if parent.state() != w["provenance"]["parent_state"]:
        raise AssertionError("Parent state provenance mismatch")
    if altered.state() != w["provenance"]["disturbed_initial_state"]:
        raise AssertionError("Disturbance provenance mismatch")
    with UniverseArchive(db_path) as archive:
        r = {name: archive.verify(name) for name in ("control", "disturbed")}
        if archive.db.execute("SELECT payload_json FROM events WHERE name=? AND seq=0", ("control",)).fetchone()[0] != canonical({"action": "initialize", "state": parent.state()}):
            raise AssertionError("Control initial archive does not match provenance")
        if archive.db.execute("SELECT payload_json FROM events WHERE name=? AND seq=0", ("disturbed",)).fetchone()[0] != canonical({"action": "initialize", "state": altered.state()}):
            raise AssertionError("Disturbed initial archive does not match provenance")
    if r != w["replay_verification"]:
        raise AssertionError("Archived replay diverges from manifest")
    if r["control"]["final_state_hash"] != item["control"]["final_state_hash"]:
        raise AssertionError("Control final state mismatch")
    if r["disturbed"]["final_state_hash"] != item["injured"]["final_state_hash"]:
        raise AssertionError("Disturbed final state mismatch")
    return {"verified": True, "parent_state_hash": digest(parent.state()),
            "disturbed_initial_state_hash": digest(altered.state()),
            "control": r["control"], "disturbed": r["disturbed"]}


def main() -> None:
    p = argparse.ArgumentParser(description="Genesis Seed 0.3: disturbance screening (original physics unchanged)")
    sub = p.add_subparsers(dest="command", required=True)
    s = sub.add_parser("experiment", help="screen externally disturbed candidate nets and archive reproducible witness")
    s.add_argument("--seeds", type=int, nargs="+", default=[247, 261])
    s.add_argument("--checkpoints", type=int, nargs="+", default=[16, 32])
    s.add_argument("--horizon", type=int, default=96)
    s.add_argument("--capacity", type=int, default=256)
    s.add_argument("--fuel", type=int, default=600)
    s.add_argument("--max-swaps", type=int, default=12)
    s.add_argument("--random-schedules", type=int, default=2)
    s.add_argument("--db", default="resilience_world.sqlite")
    s.add_argument("--report", default="resilience_report.json")
    v = sub.add_parser("verify", help="verify both archives, reconstruction and intervention provenance")
    v.add_argument("--db", default="resilience_world.sqlite")
    v.add_argument("--report", default="resilience_report.json")
    args = p.parse_args()
    if args.command == "experiment":
        result = experiment(args)
        print("SCREENED", result["screened_trials"])
        print("SUMMARY", canonical(result["summary"]))
        chosen = result["witness"]["selection"]
        print("WITNESS", canonical({k: chosen[k] for k in ("seed", "checkpoint_tick", "scheduler", "intervention", "classification", "reentry")}))
        print("VERIFY", canonical(verify(args.db, args.report)))
        print("REPORT", args.report)
    else:
        print("VERIFY", canonical(verify(args.db, args.report)))


if __name__ == "__main__":
    main()
