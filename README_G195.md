# Genesis 1.95 (G-195)

Python 3 standard library only. Extract archive to a fresh directory. From that directory:

```
python -S g195_verify_package.py
python -S -m unittest test_g195 test_g194
python -S g195_demo.py
```

To regenerate evidence (prefer separate commands to avoid execution time limits):

```
python -S g195_research.py screen
python -S g195_research.py search
python -S g195_audit.py
```

The evidence JSON files are deterministic in the tested environment. Regenerate only in a working copy. `g195_demo.py --full` additionally regenerates in memory but may exceed short process limits. The kernel is unchanged. The main report is `genesis_1_95_report.md`. This release demonstrates finite two-lineage production and exact capacity certificates under stated causal assumptions, not autonomous reproduction.
