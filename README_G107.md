# Genesis Seed 1.07 (G-107)

Read genesis_1_07_report.md for exact theorem statements, counts and limitations.
Run from the extracted archive root with Python 3:

```
python g107_verify_package.py
python -m unittest -v test_g107
```

Individual tests can run in three batches as recorded in g107_tests.txt. Experiment scripts: g107_cycles.py (local predictor), g107_inverse_macro.py (inverse synthesis), g107_search.py (target and forward audits), g107_frozen.py (projection/saturation), g107_validate.py (certificate replay and exact closure comparison). Saved JSON results reproduce the test outputs. Do not regenerate files before verifying the manifest. No founding-kernel changes; no external packages needed for these experiments.
