# Genesis 1.62 — G-162
Extract the cumulative archive into a new directory. Run from that directory:

```
python -S g162_verify_package.py
python -S g162_demo.py
python -S -m unittest test_g162 test_g161
```

These use the Python standard library. Optional reproducibility in a working copy (regenerates evidence): `python -S g162_phase.py`, `python -S g162_multicut.py`, `python -S g162_neighborhood.py`. Read `genesis_1_62_report.md` for results, proof hypotheses, limits and next objective. Exact returning productive reproduction remains unresolved. Founding kernel unchanged.
