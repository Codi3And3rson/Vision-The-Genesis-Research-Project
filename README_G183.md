# Genesis 1.83 — G-183

Extract the archive into a fresh directory. Standard library only:

```
python -S g183_verify_package.py
python -S g183_demo.py
python -S -m unittest test_g183
```

Optional deterministic regeneration: `python -S g183_demo.py --full` (slower). See `genesis_1_83_report.md` for assumptions, results and limitations. Fair native scheduling completes the construction history, but does not guarantee a simultaneous exact newborn boundary. The retained template chain uses finite preinstalled copiers and decoders; no controller regeneration or reproduction is claimed.
