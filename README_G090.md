# G-090 — Native resource differentiation and connected retention
Partial success: type-sensitive traversal, preserved unused branches, a guarded native receipt interface, and passive connected retention. No independent value assessment or native resource re-access.

Run from extracted package:

```sh
python g090_experiment.py
python -m unittest -v test_g090 test_g089.G089.test_kernel test_g089.G089.test_literal test_g089.G089.test_resource_limits
python g090_verify_package.py
```

Files: `g090_selection.py` (resource grammar and auditor), `g090_dock.py` (protected receiver interface), `g090_retention.py` (passive connected storage junction), `g090_experiment.py` (deterministic experiments), `g090_results.json` (results and traces), `test_g090.py`, `g090_tests.txt`, `genesis_0_90_report.md`, `G090_FILE_MANIFEST.json`. All inherited files unchanged. See report for scientific limits and G-091 direction.
