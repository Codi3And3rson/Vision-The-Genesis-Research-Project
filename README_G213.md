# G-213 — branching native gate

G-213 tests a five-Gamma core/helper/tree-gate module with two identical eight-Delta packets. Its blocker is natively rebuilt. Some executions protect the handoff, but **schedule-independent protection fails**: a shortest 13-event prefix exposes the next core or gate-copy entry before the exact module interface is restored.

Complete exploration covers 2,362 states modulo fresh-ID renaming and all 9,669 enabled native transitions. All 31,257,645,525,443,520 maximal schedules finish after 32 events with the whole final module restored. Only 4,989,423,772,569,600 schedules protect the exact cleanup-inclusive intermediate boundary. Allowing detached leftover material does not remove the safety failure.

The kernel is unchanged. Inputs are identical; no runtime wiring edits, gate bank, prepared Gamma replacement gates, scheduler restrictions, or synchronization rule is used. The conditional three-packet success extension is not warranted because the two-packet safety requirement is already refuted.

Read [the report](genesis_2_13_report.md) for the topology, exact boundary definition, local failure, and finite/general distinction.

```powershell
python -S g213_explore.py
python -S -m unittest -v test_g213 test_genesis
```

- `g213_topology.py`: initialization, exact observations, native trace replay.
- `g213_explore.py`: complete unfiltered exploration and fresh-ID quotient.
- `g213_graph.json`: complete graph, all edges, representative reconstruction data.
- `g213_evidence.json`: counts, protected witness, history-class witnesses, shortest core/gate-entry counterexamples.
- `test_g213.py`: six focused verification tests; run with 11 unchanged kernel/archive tests.
- `g213_tests.txt`, `g213_validation.json`: recorded validation and artifact hashes.

Only the new G-213 evidence JSON files are written by the probe. Inherited artifacts remain unchanged.
