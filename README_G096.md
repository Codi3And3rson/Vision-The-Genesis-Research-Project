# G-096 — Growth-cycle exclusion and bounded productive recurrence
Read `genesis_0_96_report.md` for the theorem, exact example, experimental scope and limitations.
Run from the extracted package root with Python 3:

```
python g096_verify_package.py
python -m unittest -v test_g096
```

Reproduce saved experiments on a working copy: `python g096_experiment.py 2`, then `3` and `4`; `python g096_growth_search.py`; `python g096_pumping.py`; `python g096_small_pumps.py`. The 96-case retry is reproduced by the tests. Do not overwrite the archived evidence if verifying the manifest. The original kernel is unchanged.
