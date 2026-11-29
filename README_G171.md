# Genesis 1.71 — G-171

Extract the cumulative ZIP to a new directory. Run:

```
python -S g171_verify_package.py
python -S g171_demo.py
python -S -m unittest test_g171 test_g170
```

The standard-library-only demo regenerates all 108 symbolic search cases, the native signature and positive-target audits, and the 12 independently enumerated negative controls. `--quick` regenerates the 108 searches but uses stored audit summaries. The individual generators are `g171_experiment.py`, `g171_experiment.py audit`, and `g171_negative.py`; regenerate in a separate working copy. The founding kernel is unchanged. Exact reproductive restoration remains unresolved.
