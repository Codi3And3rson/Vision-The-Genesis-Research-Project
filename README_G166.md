# Genesis 1.66 — G-166
Extract the cumulative archive into a new directory and run:

```
python -S g166_verify_package.py
python -S g166_demo.py
python -S -m unittest test_g166 test_g165 test_g164 test_g163 test_g162 test_g161
```

Standard library only. Optional research regeneration (working copy; replaces evidence): `python -S g166_research.py`, `python -S g166_lineage.py`. The demo regenerates round, embedding and lineage evidence and checks prefix accounting; the targeted test recomputes one prefix case. Read `genesis_1_66_report.md` for theorems, caps and limitations. Exact productive self-embedding remains unresolved; founding kernel unchanged.
