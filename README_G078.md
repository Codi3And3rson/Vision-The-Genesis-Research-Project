# G-078 — Integrated downstream economy

Run `python g078_downstream.py` to reproduce both new search families and the inherited baseline audit. Run `python -m unittest -v test_g078 test_g077` for the twelve regression tests. Run `python g078_verify_package.py` on the original archive extraction before regenerating results (the manifest records the distributed files).

Read `genesis_0_78_report.md` and `g078_results.json` for the conditional connected-tail bound, 14,944 negative candidate decisions, and positive calibration. This is a negative result within the tested families, not a universal impossibility theorem. The founding kernel is unchanged. The independent trees are a deterministic seeded sample; the reconnection family is exhaustive as defined.
