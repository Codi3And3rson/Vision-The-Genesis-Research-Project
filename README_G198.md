# Genesis Seed 1.98

Python standard library for the core research. Optional SciPy for independent binary optimization. Run from the extracted archive root:

```powershell
python -S g198_verify_package.py
python -S g198_demo.py
python -S -m unittest test_g198 test_g197
```

Regeneration commands (these overwrite only G-198 evidence in the extracted research copy; verify the original archive first):

```powershell
python -S g198_research.py
python -S g198_deep.py
python -S g198_union.py
python -S g198_audit.py
python -S g198_cut_audit.py
# Optional; requires NumPy and SciPy
python g198_milp_audit.py
```

`g198_recovery.json`, `g198_deep.json`, `g198_union.json` hold the complete 40-interaction exclusion evidence. `g198_audit.json`, `g198_cut_audit.json`, and `g198_milp_audit.json` hold independent audit results. `g198_refine.py` and `g198_refined.json` preserve an exploratory partial capped topology-cut attempt; they are not necessary for the conclusion. See `genesis_1_98_report.md` for assumptions, proof arguments, counts and limitations. No unrestricted sterility or autonomous reproduction is claimed.
