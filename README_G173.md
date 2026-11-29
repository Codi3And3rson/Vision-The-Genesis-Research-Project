# Genesis 1.73 — G-173
Extract the cumulative ZIP to a new directory. Python standard library only:

```powershell
python -S g173_verify_package.py
python -S g173_demo.py
python -S -m unittest test_g173 test_g172 test_g171 test_g170
```

Default demo regenerates representative exclusion certificates for every endpoint target. `python -S g173_demo.py --full` regenerates all G-173 searches and audits; run in a working copy because experiment files are rewritten. No kernel modifications. Read genesis_1_73_report.md for proof scope and limitations.
