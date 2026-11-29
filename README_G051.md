# Genesis 0.51 — Connected native Boolean networks

**G-051 status:** a twelve-agent closed-net construction computes the complete
three-input truth table `NAND(NAND(A,B),C)`. A separate eight-agent witness
proves that the native-born G-050 NAND carrier can directly interact on its
principal port with an independently initialized third-input agent. Both are
fully native after initialization and use the unchanged Genesis 0.1 kernel.

**Important scope:** these two complementary witnesses do not together prove
that two isolated, reusable G-050 NAND modules can be plugged together. The
12-agent output uses a valid default-zero encoding in three branches, and the
GGG/GGD third-input activation does not descend through the first receiver's
rewrite (though it depends on the same native upstream source). A four-NAND
XOR circuit is **not** established.

## Reproduce

From the root of the extracted ZIP, using Python 3.10+:

```sh
python g051_composition.py
python -m unittest -q test_g051
python g051_verify_package.py --full
python g050_verify_package.py --full
```

`g051_verify_package.py --full` checks the complete SHA-256 manifest, inherited
G-050 and founding source hashes, independently reconstructs both 8-case
witness families (177 native interactions) and recomputes the experiments,
interventions and scheduler/relabeling panel.

## New files

- `g051_composition.py`: the 8-agent direct and 12-agent three-input closed nets,
  native rewrite driver, lineage tracking, zero-host-contact controls and tests.
- `g051_results.json`: all original states, complete native rewrite traces,
  terminal states, causal cuts, and sampled robustness observations.
- `g051_truth_table.csv`: 8-row NAND-of-NAND and direct-witness truth tables,
  including default-output and native-birth indicators.
- `g051_causal_trace.csv`: 177 native-event records with parent links and state
  hashes, across the 16 independently built worlds.
- `test_g051.py`: 57 unit tests, including per-case, intervention, lineage,
  output and native replay tests.
- `g051_verify_package.py`: independent release auditor and trace replayer.
- `g051_search.py`, `g051_compose_probe.py`, `g051_direct_search.py`: finite,
  exploratory probes retained as research context, not exhaustive searches.
- `genesis_0_51_report.md`: scientific interpretation, construction, limitations.
- `G051_REGRESSION_*.log`, `g051_regression_groups.json`: inherited regressions.
- `G051_FILE_MANIFEST.json`: SHA-256 checksums, excluding itself.

## Operational interpretation

The host chooses the initial symbols of A, B and C in **separate** initialized
worlds, but never changes the net after time zero. Only the pre-existing
`Universe.rewrite` applies computation; the scheduler chooses which available
native interaction to execute. Every stage, its carrier origin and its
terminal observation can be independently replayed from the archived states.

No randomness or independent information is created: given an initial state
and a deterministic schedule, the results are determined. The world does not
autonomously manufacture new modules, select its own goals or receive unlimited
messages. The result is finite, native, multi-input computation.
