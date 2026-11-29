# Genesis 1.76 — G-176
Extract to a fresh directory. Standard-library verification:

```
python -S g176_verify_package.py
python -S g176_demo.py
python -S -m unittest test_g176 test_g175
```

Default demo replays native upper-bound witnesses; it does not rerun all negative endpoint searches. `python -S g176_demo.py --full` is a longer optional regeneration and exceeded the research execution limit on the attempted second run. Original experiments completed. Optional regeneration in a working copy: `python -S g176_experiment.py`, `python -S -c "from g176_deficit import *; save('g176_audit.json',dict(rows=audit()))"`, `python -S g176_compare.py`, `python -S g176_ledger.py`. Read `genesis_1_76_report.md` for exact scope and limitations. Reproduction unresolved; founding kernel unchanged.
