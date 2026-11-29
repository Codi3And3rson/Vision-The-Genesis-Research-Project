# Genesis Seed 0.56 — G-056: Native self-timed communication

**Research result:** Two nine-agent, symbol-specific initial nets establish that the original Genesis rewrite rules can **causally arm** an output relay only after a newly generated carrier has both auxiliary ports clean. The result is robust to **all six possible orders** of the three independent prerequisite interactions, unlike G-055's initially armed relay. A common independent receiver variant then consumes the cleaned carrier through a native interaction, without any host action after initialization.

**Unresolved:** The gamma and delta witnesses require *different initial edges*. A single initial topology with a variable binary symbol, identical physical interface, autonomous cleanup, and composable NAND/XOR is **not demonstrated**. The local 3,648-design search found none within its stated family; this is not an impossibility theorem.

## Reproduce (Python 3.11+)

From this extracted archive directory:

```bash
python -m unittest -q test_g056
python g056_verify_package.py
python g056_verify_package.py --full
python g056_regressions.py
```

`--full` regenerates and compares the experiment, all 24 scheduling completions, and the 3,648-design bounded screen to the archived JSON, in addition to verifying every release SHA-256 digest, all G-055 files and the 120 founding modules. Running the complete regression suite writes a new summary/log set, so do that in a **copy** rather than altering the sealed archive directory.

## New files

- `g056_selftimed.py`: two exact nine-agent nets, native receiver, independent stage scheduling enumeration, cut-wire controls, robust scheduling/relabel tests, experiment generation.
- `g056_screen.py`: deterministic, explicitly bounded two-symbol same-wiring search.
- `test_g056.py`: new acceptance tests (41 cases).
- `g056_verify_package.py`: independent event-by-event replay and archive integrity verification.
- `g056_results.json`, `g056_screen.json`: recorded results, all baseline and cut-control states and native event hashes.
- `g056_truth_table.csv`, `g056_causal_trace.csv`: compact four-world outputs and 22 baseline native interactions.
- `genesis_0_56_report.md`: mathematical construction, causal argument, scope and limitations.
- `G056_REGRESSION_*.log`, `G056_REGRESSION_SUMMARY.json`: six disjoint regression outputs.
- `G056_FILE_MANIFEST.json`: checksums for every archive member other than this manifest itself.

The founding six rewrite laws in `genesis_kernel.py` were not changed, and every file from Seed 0.55 remains byte-for-byte unchanged. The host still specifies the initial universe, chooses which enabled native rewrite to execute, and reads the result. It does not create agents, attach packets, or change wires during execution.
