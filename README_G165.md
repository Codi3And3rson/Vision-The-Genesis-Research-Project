# Genesis 1.65 — G-165
Extract the cumulative archive into a new folder. From that folder run:

```
python -S g165_verify_package.py
python -S g165_demo.py
python -S -m unittest test_g165 test_g164 test_g163 test_g162 test_g161
```

All use Python standard library only. Optional research regeneration (use a working copy; evidence JSONs are replaced): `python -S g165_research.py`, `python -S g165_causal.py`, `python -S g165_deep.py`. The demo replays stored positive witnesses and reruns filter and causal audits; it does not rerun all full frontiers. See `genesis_1_65_report.md`. Exact productive self-embedding remains unresolved; founding kernel unchanged.
