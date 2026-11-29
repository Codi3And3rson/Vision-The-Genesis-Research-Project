# Genesis G-196

Use Python 3 and extract the complete cumulative archive into a new directory. No third-party dependencies are required for the new experiment.

```powershell
python -S g196_verify_package.py
python -S -m unittest test_g196 test_g195
python -S g196_demo.py
```

To regenerate separately, use `python -S g196_research.py profiles`, `python -S g196_research.py search`, then `python -S g196_audit.py`. These regenerate evidence files. A combined `python -S g196_demo.py --full` is available but can exceed execution limits. Manifest verification checks exact file bytes; preserve an untouched archive for verification before regenerating. The original full experiment, independent audit and targeted tests passed; the combined second full regeneration did not finish within the command limit.

See `genesis_1_96_report.md` for mathematical assumptions, results and limitations. `g196_profiles.json`, `g196_search.json`, `g196_audit.json` retain native traces and controls. No autonomous reproduction claimed.
