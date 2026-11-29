"""Run the focused G-212 safety/liveness experiment and preserve its graphs."""
import hashlib
import json
from pathlib import Path

import genesis_kernel
from g209_probe import KERNEL_HASH
from g212_explore import run_all
from g212_internal_blocker import run as blocker_counterexample

ROOT = Path(__file__).resolve().parent


def run():
    actual = hashlib.sha256(Path(genesis_kernel.__file__).read_bytes()).hexdigest()
    assert actual == KERNEL_HASH, "Founding kernel changed"
    cases = run_all()
    blocker = blocker_counterexample()
    graphs = {"schema": "genesis-g212-all-native-transition-graphs-v1",
              "kernel_sha256": actual,
              "reconstruction": "Each node is reconstructed from the initial state along any incoming path of native pair rewrites; its full-state digest must match. Every enabled pair is an outgoing edge for complete graphs. Node observations plus the history_rule preserve all unsafe histories, not just their example traces.",
              "cases": [{"permutation": c["summary"]["permutation"], **c["graph"]} for c in cases]}
    graph_bytes = (json.dumps(graphs, sort_keys=True, separators=(",", ":")) + "\n").encode("utf-8")
    (ROOT / "g212_graphs.json").write_bytes(graph_bytes)
    complete = all(c["summary"]["complete"] for c in cases)
    witnesses = [w["trace"] for c in cases for w in c["terminal_witnesses"]]
    witnesses += [c["shortest_premature_prefix"] for c in cases if c["shortest_premature_prefix"] is not None]
    result = {
        "schema": "genesis-g212-safety-liveness-v1", "kernel_sha256": actual,
        "contract": {
            "family": "All six uniform assignments of physical ports 0,1,2 to R's gate-entry, service-signal, and continuation roles. Both packets use the same assignment; species, module, other wires, and packet population stay fixed.",
            "safety": "No principal interaction involving ANY agent of packet two may be enabled before an exact native whole-module return with that packet intact and no unexplained material. Once that boundary has been reached, later packet activity is legitimate; the observational admission flag does not alter execution.",
            "liveness": "Existence of a native path through first whole-module renewal to consumption of both packets and exact native terminal module return. Also report whether all maximal paths reach the terminal return and whether some skip the intermediate renewal boundary.",
            "execution": "Every enabled pair is explored, including premature ones. No scheduling filter, priority rule, blocking oracle, runtime wiring edit, prepared gate bank, or kernel modification is used.",
            "bounds": "50,000 discovered states and 40 events per variant; capacity/fuel 80 inherited from the construction. Any cutoff makes the safety/liveness classification unresolved. Complete finite graphs have no cutoff and establish all-schedule results for that exact two-packet construction.",
            "invariants": "The principal-entry obstruction and outgoing-principal frozen-chain invariant are separately derived local arguments in the report. They are not inferred merely from a failed bounded search.",
            "counterexamples": "All transitions and observations are retained in g212_graphs.json, preserving every violating finite history compactly. Shortest premature prefixes, one complete witness per terminal/history class, and the separate internal-blocker counterexample are included here.",
        },
        "graph_archive": {"file": "g212_graphs.json", "sha256": hashlib.sha256(graph_bytes).hexdigest(), "bytes": len(graph_bytes)},
        "cases": [{k: v for k, v in c.items() if k != "graph"} for c in cases],
        "internal_blocker_counterexample": blocker,
        "summary": {
            "variants": len(cases), "all_graphs_complete": complete,
            "states": sum(c["summary"]["states_discovered"] for c in cases),
            "edges": sum(c["summary"]["edges"] for c in cases),
            "max_events_observed": max(c["summary"]["max_depth"] for c in cases),
            "max_population_observed": max(c["summary"]["max_population"] for c in cases),
            "maximal_native_schedules": sum(c["summary"].get("maximal_paths", 0) for c in cases) if complete else None,
            "safe_variants": [c["summary"]["permutation"] for c in cases if c["summary"].get("safety") == "proved_for_complete_finite_graph"],
            "live_variants": [c["summary"]["permutation"] for c in cases if c["summary"].get("renewal_then_subsequent_processing_possible")],
            "safe_and_live_variants": [c["summary"]["permutation"] for c in cases if c["summary"].get("safety") == "proved_for_complete_finite_graph" and c["summary"].get("renewal_then_subsequent_processing_possible")],
            "strict_safe_live_schedules": sum(c["summary"].get("strict_safe_live_paths", 0) for c in cases) if complete else None,
            "internal_blocker_refuted_after_events": len(blocker["events"]),
            "explicit_witnesses": len(witnesses) + 1,
            "explicit_witness_event_records": sum(len(w["events"]) for w in witnesses) + len(blocker["events"]),
        },
    }
    (ROOT / "g212_evidence.json").write_bytes((json.dumps(result, sort_keys=True, indent=2) + "\n").encode("utf-8"))
    return result


if __name__ == "__main__":
    print(json.dumps(run()["summary"], indent=2))
