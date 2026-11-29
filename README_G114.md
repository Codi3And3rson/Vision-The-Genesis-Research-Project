# Genesis 1.14 — G-114

Read `genesis_1_14_report.md`. New work: direct labeled dependency cuts and exact passive-population prediction, targeted balanced macro search, explicit topology/owner correspondence, independent native classifications. Founding kernel unchanged.

Reproduce in a working copy (Python 3, NetworkX; inherited tests may need NumPy/SciPy):

```sh
python g114_cuts.py
python g114_return.py
python g114_controls.py
python -m unittest -v test_g114
```

Verify the distributed archive before modifying it: `python g114_verify_package.py`.
Evidence: `g114_cuts.json`, `g114_return.json`, `g114_controls.json`, `g114_tests.txt`.
No bounded renewal or autonomous inhabitant is claimed. G-115 is specified in the report.
