# Genesis 1.61 — G-161
Extract the cumulative archive to a new directory. Run:

```
python g161_verify_package.py
python g161_demo.py
python -m unittest test_g161
```

The three commands use Python standard library only. The full search is optional and much slower: `python g161_search.py`, `python g161_phase.py`, `python g161_controls.py`, `python g161_verify.py`, `python g161_alternate.py`. These regenerate evidence (run in a working copy rather than the verified archive). The inherited full regression uses optional dependencies. Read `genesis_1_61_report.md` for conditions, evidence and limitations. Exact productive self-embedding remains unresolved. The founding kernel is unchanged.
