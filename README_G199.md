# Genesis Seed 1.99

The cumulative archive preserves the original interaction-combinator kernel and all G-198 manifest entries.

Run from the extracted directory with Python 3.10+:

```powershell
python -S g199_verify_package.py
python -S g199_demo.py
python -S -m unittest test_g199 test_g198
```

To regenerate the evidence, run the following separately (the combined execution can exceed a single command budget):

```powershell
python -S g199_research.py
python -S g199_audit.py
python -S g199_recovery.py
python -S g199_recovery.py 24
python -S g199_refine.py
python -S g199_math_audit.py
```

Regeneration overwrites G-199 evidence; use a copy of the archive for experimentation. The package integrity verifier checks original byte identities. All G-199 scripts use only standard-library dependencies. The founding kernel is not modified. See genesis_1_99_report.md for proof assumptions, results and limitations.
