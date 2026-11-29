# Genesis 1.68 — G-168
Extract the cumulative archive into a fresh directory. Run:

```powershell
python -S g168_verify_package.py
python -S g168_demo.py
python -S -m unittest test_g168 test_g167 test_g166 test_g165 test_g164 test_g163 test_g162 test_g161
```

Standard library only. `python -S g168_demo.py --full` also regenerates the longer capped local repair searches. Optional evidence regeneration in a working copy: `python -S g168_research.py`, `python -S g168_repair.py`, `python -S g168_factor.py`. These overwrite evidence files. See `genesis_1_68_report.md` for proof conditions, experimental scope, and limitations. Exact returning productive reproduction remains unresolved; founding kernel unchanged.
