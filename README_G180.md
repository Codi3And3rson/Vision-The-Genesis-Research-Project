# Genesis 1.80 — G-180
Extract to a new directory. Python standard library only:

```
python -S g180_verify_package.py
python -S g180_demo.py
python -S -m unittest test_g180
```

Optional complete deterministic regeneration: `python -S g180_demo.py --full`. `python -S g180_research.py` writes evidence JSON; use a working copy if preserving the manifest. See `genesis_1_80_report.md`. Host encoding and decoding are not native interactions. Exact reproduction remains unresolved.
