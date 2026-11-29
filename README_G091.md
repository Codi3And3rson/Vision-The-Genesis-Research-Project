# G-091 — Native re-access of retained resources

Read `genesis_0_91_report.md` for the exact mechanism and limitations. The founding kernel is unchanged. All code uses the Python standard library.

- `python g091_verify_package.py` verifies the cumulative manifest and inherited hashes.
- `python g091_experiment.py` reproduces the new audits and inherited G-086 baseline checks, writing `g091_results.json`. Run in a separate working copy to preserve the release manifest.
- `python -m unittest -v test_g091 test_g090.G090.test_selective_retention test_g090.G090.test_bypass test_g086.TestG086.test_shared_role_connections` reproduces the selected test suite.

The observer and resource grammar are research tools, not new kernel semantics. Native request cells protect payload activation but not every internal request signal. G-092 targets state-dependent resource demand rather than further circuit economy.
