# Genesis 1.86 — G-186
Extract the cumulative archive into a fresh directory. Run with Python 3.10+ and the standard library:

```powershell
python -S g186_verify_package.py
python -S g186_demo.py --full
python -S -m unittest test_g186 test_g185
```

The full demo regenerates the bounded graft and feedback searches and replays positive and negative certificates. Omit `--full` for trace replay without search regeneration. The source generators `g186_research.py`, `g186_transducer.py`, `g186_hereditary.py`, and `g186_feedback.py` may regenerate their respective JSON evidence in a separate working copy. Regeneration changes evidence files and should not be done in a verified release directory. See `genesis_1_86_report.md` for formulas, experimental scope, limits, and next objective. The kernel is unchanged. The returning parents emit transient computational jobs, not independently renewing descendants.
