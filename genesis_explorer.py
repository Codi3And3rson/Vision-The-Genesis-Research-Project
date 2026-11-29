"""GENESIS Seed 0.2: a reproducible organization explorer, NOT new physics.

Explores initial interaction nets, measures bounded ongoing activity, finds
repeated exact port-labelled graph structures up to node relabelling, and
archives a replayable witness. Only Lafont's original six rewrite rules run.
"""
from __future__ import annotations

import argparse
import json
import random
from collections import Counter
from pathlib import Path
from typing import Any

from genesis_kernel import ARITY, Universe, UniverseArchive, canonical, digest

EXACT_GRAPH_LIMIT = 32


def random_net(seed: int, n_agents: int = 6, *, capacity: int = 256,
               fuel: int = 500, open_probability: float = 0.1) -> Universe:
    """Make a graph using only the original combinator agents and valid ports.

    The seeded RNG changes INITIAL CONDITIONS, never the rewrite laws. At least
    one initial principal/principal pair is planted to make the trial non-idle.
    That is a search bias, not evidence of spontaneous origin.
    """
    if n_agents < 2 or n_agents > capacity:
        raise ValueError("n_agents must be between 2 and capacity")
    if not 0 <= open_probability <= 1:
        raise ValueError("open_probability must be between 0 and 1")
    if fuel < 1:
        raise ValueError("fuel must be positive")
    rng = random.Random(seed)
    syms = [rng.choices(("gamma", "delta", "epsilon"),
                        weights=(0.50, 0.45, 0.05))[0]
            for _ in range(n_agents)]
    if "gamma" not in syms:
        syms[0] = "gamma"
    if "delta" not in syms:
        syms[1] = "delta"
    u = Universe(capacity=capacity, fuel=fuel)
    ids = [u.new_agent(s) for s in syms]
    principal_ports = [(node, 0) for node in ids]
    rng.shuffle(principal_ports)
    nlinks = rng.randrange(1, max(2, n_agents // 3))
    for _ in range(nlinks):
        if len(principal_ports) < 2:
            break
        u.connect(principal_ports.pop(), principal_ports.pop())
    remaining_ports = principal_ports + [
        (node, port) for node, sym in zip(ids, syms)
        for port in range(1, ARITY[sym] + 1)
    ]
    rng.shuffle(remaining_ports)
    while len(remaining_ports) > 1:
        a = remaining_ports.pop()
        if rng.random() < open_probability:
            continue
        u.connect(a, remaining_ports.pop())
    u.validate()
    return u


def canonical_structure(universe: Universe) -> str | None:
    """Exact canonical shape of a small port-labelled graph, ignoring IDs.

    Handles disconnected components, loops and open ports. Evaluates each
    possible component root with deterministic port-ordered traversal and
    chooses the smallest encoding. Matching encodings mean port-preserving
    graph isomorphism; they do NOT prove identical future schedules because
    the core's active-pair scheduler is based on numeric agent IDs.
    """
    if len(universe.agents) > EXACT_GRAPH_LIMIT:
        return None
    remaining = set(universe.agents)
    components = []
    while remaining:
        root = min(remaining)
        visited = {root}
        queue = [root]
        for node in queue:
            for p in range(ARITY[universe.agents[node]] + 1):
                other = universe.wires.get((node, p))
                if other is not None and other[0] not in visited:
                    visited.add(other[0])
                    queue.append(other[0])
        remaining.difference_update(visited)
        components.append(visited)

    def encode(root: int) -> str:
        numbered = {root: 0}
        queue = [root]
        description = []
        for node in queue:
            ports = []
            for p in range(ARITY[universe.agents[node]] + 1):
                target = universe.wires.get((node, p))
                if target is None:
                    ports.append(None)
                    continue
                neighbor, neighbor_port = target
                if neighbor not in numbered:
                    numbered[neighbor] = len(numbered)
                    queue.append(neighbor)
                ports.append([numbered[neighbor], neighbor_port])
            description.append([universe.agents[node], ports])
        return canonical(description)

    return canonical(sorted(min(encode(root) for root in component)
                            for component in components))


def observed_period(signatures: list[str | None], max_period: int = 32) -> int | None:
    """Detect a repeated suffix spanning at least four observed copies.

    This is a finite-horizon observation, never a proof of eternal cycling.
    """
    m = len(signatures)
    for period in range(1, min(max_period, (m - 1) // 4) + 1):
        if all(signatures[m - 1 - k] is not None and
               signatures[m - 1 - k] == signatures[m - 1 - k - period]
               for k in range(3 * period)):
            return period
    return None


def evaluate(world: Universe, steps: int) -> dict[str, Any]:
    """Run one trial on a clone, reporting observations rather than claims."""
    if steps < 1:
        raise ValueError("steps must be positive")
    u = Universe.from_state(world.state())
    signatures = [canonical_structure(u)]
    counts = [len(u.agents)]
    active = [len(u.active_pairs())]
    rules: Counter[str] = Counter()
    stop_reason = "step_limit"
    for _ in range(steps):
        if not u.active_pairs():
            stop_reason = "normal_form"
            break
        if u.fuel <= 0:
            stop_reason = "fuel_exhausted"
            break
        try:
            event = u.step()
        except RuntimeError as exc:
            if "capacity" in str(exc) or "slots" in str(exc):
                stop_reason = "capacity_limited"
                break
            raise
        assert event is not None
        rules[event["rule"]] += 1
        signatures.append(canonical_structure(u))
        counts.append(len(u.agents))
        active.append(len(u.active_pairs()))
    else:
        if not u.active_pairs():
            stop_reason = "normal_form"
        elif u.fuel <= 0:
            stop_reason = "fuel_exhausted"
    seen: dict[str, int] = {}
    first_repeat = None
    for tick, s in enumerate(signatures):
        if s is None:
            continue
        if s in seen and first_repeat is None:
            first_repeat = {"first_tick": seen[s], "second_tick": tick}
        seen.setdefault(s, tick)
    period = observed_period(signatures)
    return {
        "steps_executed": u.tick - world.tick,
        "stop_reason": stop_reason,
        "initial_agents": len(world.agents),
        "final_agents": len(u.agents),
        "min_agents": min(counts),
        "max_agents": max(counts),
        "final_active_pairs": len(u.active_pairs()),
        "first_isomorphic_repeat": first_repeat,
        "observed_suffix_period": period,
        "structural_tracking_limit": EXACT_GRAPH_LIMIT,
        "rule_counts": dict(sorted(rules.items())),
        "final_state_hash": digest(u.state()),
    }


def rank(candidate: dict[str, Any]) -> tuple[int, int, int, int, int]:
    """Research preference: finite repeat, activity, and small footprint."""
    return (
        int(candidate["observed_suffix_period"] is not None),
        int(candidate["final_active_pairs"] > 0),
        candidate["steps_executed"],
        -candidate["max_agents"],
        -candidate["seed"],
    )


def save_witness(db_path: str, world_name: str, seed_world: Universe,
                 expected: dict[str, Any]) -> dict[str, Any]:
    with UniverseArchive(db_path) as archive:
        archive.initialize(world_name, seed_world)
        live = archive.load(world_name)
        for _ in range(expected["steps_executed"]):
            event = live.step()
            if event is None:
                raise AssertionError("Witness stopped before expected")
            archive.commit_step(world_name, live, event)
        verified = archive.verify(world_name)
        if verified["final_state_hash"] != expected["final_state_hash"]:
            raise AssertionError("Witness differs from dry-run")
        return verified


def search(args: argparse.Namespace) -> dict[str, Any]:
    if args.trials < 1 or args.steps < 1:
        raise ValueError("trials and steps must be positive")
    if args.fuel < args.steps:
        raise ValueError("fuel must be >= steps for a full search horizon")
    top = []
    metrics = Counter()
    best = None
    for seed in range(args.seed_start, args.seed_start + args.trials):
        u = random_net(seed, n_agents=args.agents, capacity=args.capacity,
                       fuel=args.fuel, open_probability=args.open_probability)
        result = evaluate(u, args.steps)
        candidate = {"seed": seed, **result}
        metrics[result["stop_reason"]] += 1
        if result["observed_suffix_period"] is not None:
            metrics["observed_periodic_suffix"] += 1
        if best is None or rank(candidate) > rank(best):
            best = candidate
        top.append(candidate)
    assert best is not None
    top.sort(key=rank, reverse=True)
    witness_seed = random_net(best["seed"], n_agents=args.agents,
                              capacity=args.capacity, fuel=args.fuel,
                              open_probability=args.open_probability)
    initial_snapshot = witness_seed.state()
    verification = save_witness(args.db, args.world, witness_seed, best)
    report = {
        "experiment": "GENESIS G-002 / Seed 0.2: organization search",
        "physics": "UNMODIFIED: gamma, delta, epsilon; original six interaction rules",
        "generator": "seeded random port graph with at least one active pair",
        "parameters": {"seed_start": args.seed_start, "trials": args.trials,
                       "agents": args.agents, "steps": args.steps,
                       "capacity": args.capacity, "fuel": args.fuel,
                       "open_probability": args.open_probability},
        "summary": dict(sorted(metrics.items())),
        "top_candidates": top[:10],
        "selected": best,
        "witness": {"db": args.db, "world": args.world,
                    "initial_state": initial_snapshot,
                    "archive_verification": verification},
        "limitations": [
            "Initial graphs are generated by a human-programmed random search, not by organisms.",
            "Repeated isomorphic graph structures do not prove eternal periodicity under ID-based scheduling.",
            "Continued rewriting does not establish self-maintenance, repair, metabolism, or reproduction.",
            "Search results depend on the seeded generator, budget, and exploration horizon.",
        ],
    }
    Path(args.report).write_text(json.dumps(report, indent=2, sort_keys=True), encoding="utf-8")
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description="GENESIS 0.2 mathematical organization explorer")
    sub = parser.add_subparsers(dest="command", required=True)
    s = sub.add_parser("search", help="search initial configurations; archive best witness")
    s.add_argument("--trials", type=int, default=300)
    s.add_argument("--steps", type=int, default=150)
    s.add_argument("--agents", type=int, default=6)
    s.add_argument("--seed-start", type=int, default=0)
    s.add_argument("--capacity", type=int, default=256)
    s.add_argument("--fuel", type=int, default=500)
    s.add_argument("--open-probability", type=float, default=0.1)
    s.add_argument("--db", default="organization_world.sqlite")
    s.add_argument("--world", default="organization")
    s.add_argument("--report", default="organization_report.json")
    v = sub.add_parser("verify", help="check archived witness by full lawful replay")
    v.add_argument("--db", default="organization_world.sqlite")
    v.add_argument("--world", default="organization")
    i = sub.add_parser("inspect", help="report exact small-graph signature and active pairs")
    i.add_argument("--db", default="organization_world.sqlite")
    i.add_argument("--world", default="organization")
    args = parser.parse_args()
    if args.command == "search":
        result = search(args)
        print("SEARCH_SUMMARY", canonical(result["summary"]))
        print("SELECTED", canonical(result["selected"]))
        print("VERIFY", canonical(result["witness"]["archive_verification"]))
        print("REPORT", args.report)
    else:
        with UniverseArchive(args.db) as archive:
            if args.command == "verify":
                print("VERIFY", canonical(archive.verify(args.world)))
            else:
                u = archive.load(args.world)
                print("INSPECT", canonical({"tick": u.tick, "agents": len(u.agents),
                                            "active_pairs": u.active_pairs(),
                                            "isomorphic_shape_hash":
                                            digest(canonical_structure(u)) if
                                            canonical_structure(u) is not None else None,
                                            "state_hash": digest(u.state())}))


if __name__ == "__main__":
    main()
