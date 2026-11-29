# Genesis Seed 1.91

G-191 extends the unchanged interaction-combinator kernel with offline inverse synthesis, epsilon-aware repair banks, and native split/continuation certificates.

Python standard library only. From the extracted directory:

```powershell
python -S g191_verify_package.py
python -S -m unittest test_g191 test_g190
python -S g191_demo.py
```

Optional complete regeneration (longer): `python -S g191_demo.py --full`. To regenerate files separately: `python -S g191_research.py`, `python -S g191_research.py audit`, `python -S g191_audit.py`. These rewrite evidence files; use a disposable copy when preserving the released manifest.

See genesis_1_91_report.md for scope, mathematical reasoning and limits. No autonomous reproduction is claimed.
