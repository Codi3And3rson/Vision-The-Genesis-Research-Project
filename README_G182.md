# Genesis 1.82 — G-182
Extract to a fresh directory. Standard library only:

```
python -S g182_verify_package.py
python -S g182_demo.py
python -S -m unittest test_g182 test_g181
```

Optional full deterministic regeneration (slower): `python -S g182_demo.py --full`.
See `genesis_1_82_report.md` for architecture, exact resource equations, evidence and limits. The new encoding is not the G-180 format. This is native finite reconstruction with a uniform prepared decoder and a staged schedule, not autonomous reproduction. Founding kernel unchanged.
