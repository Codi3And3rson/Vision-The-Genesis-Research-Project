# Genesis 1.88 — G-188
Extract to a fresh directory. Standard-library verification:

```
python -S g188_verify_package.py
python -S -m unittest test_g188
python -S g188_demo.py
```

Optional deterministic experiment regeneration in a working copy (not the integrity-verified archive):

```
python -S g188_research.py rank
python -S g188_research.py screen
python -S g188_branches.py
```

The full screen may be substantially slower. See `genesis_1_88_report.md` for proof assumptions, scope, and limits. No autonomous reproduction demonstrated.
