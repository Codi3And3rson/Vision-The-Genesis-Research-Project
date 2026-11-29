# Genesis 1.63 — G-163
Extract the cumulative archive to a fresh directory. From that directory:

```powershell
python -S g163_verify_package.py
python -S g163_demo.py
python -S -m unittest test_g163 test_g162 test_g161
```

Standard-library replay and targeted tests. Optional search regeneration: `python -S g163_research.py` in a separate working copy, because it rewrites the evidence JSON. The search is bounded and does not prove global impossibility. Read `genesis_1_63_report.md`. No kernel changes.
