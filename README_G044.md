# Genesis Seed 0.44 — G-044: Rooted Topological Inlet Inheritance

**Outcome: a relabeling-invariant, host-resolved moving logical inlet; NOT an autonomous fixed-boundary communication service.** All six native interaction-combinator rules are unchanged. The initial five-agent seed and the fixed three-agent gamma/delta packet are inherited from G-041/G-040.

G-044 replaces G-042's numeric agent-ID prediction with a **rooted port-word**: a sequence of `(exit_port, arrival_port)` hops from the surviving root agent. After each input, native rewrites consume the selected gate and generate new delta agents with free principal ports; an external controller walks the current net from the declared root and chooses the shortest lexicographic port path to a non-root, free-principal delta agent. This path is invariant under numeric agent-ID relabeling, but **the traversal, physical target resolution, message manufacture, and physical contact are still host operations**. Neither the kernel nor the graph automatically connects new input packets.

## Evidence

- **110/256** length-eight binary histories complete, matching G-041 and G-042; no new sustained binary capacity is claimed.
- **496/496** seed relabeling checks retain the exact selected port paths; **186/186** alternate rewrite-schedule checks match.
- **100 consecutive gamma** inputs work from five prebuilt agents; the 99 later gate contacts use 99 distinct rooted port paths (2–12 hops). The run makes **301 native rewrites** and ends with **499 agents**, of which many arose from host-created packets.
- The fixed root's observation has only **two distinct terminal values** among the completed eight-message histories. It does not preserve the full message word.
- In the sham, the next packet is built but not attached: **zero** native rewrites. In a disconnected decoy control, **three** native rewrites occur, but the rooted logical inlet does not change.
- A structural nontransmission argument is documented for fixed, surviving physical dock owners with all dock ports returned free and no packet–seed principal interaction. This is not a theorem against all possible moving logical interfaces.

## Reproduce (Python standard library)

```bash
python -m unittest -q test_g044
python g044_verify_package.py
python g044_verify_package.py --full
python g043_verify_package.py
python g044_lineage.py
```

To rerun all inherited regressions as three groups:

```bash
python -m unittest -q test_genesis test_explorer test_invariant test_resilience test_recovery test_functional test_contact test_exchange test_bridge test_assimilation test_g011 test_g012 test_g013 test_g014 test_g015 test_g016 test_g017 test_g018 test_g019 test_g020
python -m unittest -q test_g021 test_g022 test_g023 test_g024 test_g025 test_g026
python -m unittest -q test_g027 test_g028 test_g029 test_g030 test_g031 test_g032 test_g033 test_g034 test_g035 test_g036 test_g037 test_g038 test_g039 test_g040 test_g041 test_g042 test_g043 test_g044
```

**Complete regression:** **1,022/1,022 PASS** (330 early, 143 middle, 549 recent, including 42 new G-044 tests). The early suite emitted non-fatal SQLite `ResourceWarning`s for unclosed connections.

## G-044 files

- `g044_lineage.py`: rooted path selector, host-mediated message sequence, binary/renaming/scheduling surveys, negative controls.
- `g044_lineage_results.json`: complete selected native event traces, all survey counts, sham and disconnected-decoy controls.
- `g044_handoff_trace.csv`: readable stage-by-stage input paths and native rule counts.
- `g044_validation.json`: recorded regression totals and package-replay verification results.
- `test_g044.py`: new focused tests.
- `g044_verify_package.py`: independent full package hashing and original-kernel native event replay, with `--full` recomputation.
- `genesis_0_44_report.md`: definitions, proof limits, measured outcomes and next objective.
- `G044_FILE_MANIFEST.json`: SHA-256 of all packaged files except the manifest itself.

**Critical limit:** A logical inlet *described* by topology is not an inlet *controlled* by native topology. G-044 does not satisfy the G-043/G-044 stronger fixed-address, no-host-routing acceptance condition. Agent births, contact routing and downstream state storage must not be conflated.
