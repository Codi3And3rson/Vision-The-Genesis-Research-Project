# Genesis 1.75 — G-175
Extract the cumulative archive into a fresh directory. From that directory run:

```
python -S g175_verify_package.py
python -S g175_demo.py
python -S -m unittest test_g175
```

Standard library only. Optional regeneration in a separate working copy: `python -S g175_research.py` and `python -S g175_evaluate.py`. These write evidence files; don't run inside the verified archive. See `genesis_1_75_report.md`. Exact reproduction remains unresolved. Founding kernel unchanged.
