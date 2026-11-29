# Genesis G-205 — Active Interface Contracts and Finite Native Composition

G-205 continues G-204 with single-port active stimuli, exact labelled endpoint
contracts, matched native-consumer experiments, and finite composition controls.
The founding `genesis_kernel.py` and every inherited G-204 artifact are preserved.

Run from this package root using Python 3.10+ and the standard library:

```powershell
python -S g205_verify_package.py
python -S g205_demo.py
python -S -m unittest test_g205 test_g205_controls test_g205_routing test_genesis test_g204
```

Regenerate the experiment and independently replay its certificates:

```powershell
python -S g205_research.py
python -S g205_audit.py
python -S g205_verify_package.py
```

The experiment writes `g205_evidence.json`; the auditor writes
`g205_audit.json`. Both use deterministic UTF-8 output and paths relative to
their own scripts. The demo is read-only. Run without Python's `-O` option:
the research certificates use assertions for validation.

The full method, results, selection rules, and limits are in
[genesis_2_05_report.md](genesis_2_05_report.md). `g205_tests.txt` and
`g205_demo.txt` retain the validation and demo output. `G205_FILE_MANIFEST.json`
binds this continuation to the original G-204 manifest and kernel.
`g205_validation.json` records the two matching regeneration hashes and the
recorded 51-test combined run, which also included inherited G-203 checks.

The 58 inherited occurrences contain 376 boundary labels. Each label is tested
with epsilon, gamma, and delta inputs under four finite scheduling policies.
Other boundary labels remain distinguishable. Only native kernel rewrites occur
after each configuration is prepared; there is no runtime host rewiring.

The native-consumer and routed-payload screens are selected from observed
single-port responses, with matched inactive-input or inactive-payload controls.
The small relay cascades are separately designed positive controls. These
experiments establish finite context-dependent functionality; they do not
establish a reusable module cycle, autonomous reproduction, evolution, or
intelligence. Normal-form endpoints alone do not rule out dormant reusable
structure under other prepared contexts.
