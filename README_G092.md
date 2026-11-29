# G-092 — state-dependent resource demand

See `genesis_0_92_report.md`. Reproduce with Python standard library:

    python g092_experiment.py
    python -m unittest -v test_g092 test_g091.G091.test_literal_requests test_g091.G091.test_trace_replay test_g091.G091.test_kernel
    python g092_verify_package.py

`g092_results.json` contains the complete configuration audits, controls, scaling counts and representative native traces. `g092_inherited.json` contains separately rerun G086 regressions. The experiment rewrites its own results JSON deterministically; the manifest verifies the packaged bytes. All earlier manifests and files are retained. No host graph changes during trials. State-dependent finite retrieval is verified; renewable autonomous demand is not.
