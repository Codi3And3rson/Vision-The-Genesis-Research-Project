# Genesis 1.84 — G-184

Extract to a fresh directory. Python standard library only for these commands.

```
python -S g184_verify_package.py
python -S -m unittest test_g184
python -S g184_audit.py
```

The full audit replays all stored native histories and regenerates the small fair-schedule audit. It may take substantially longer than the regression tests. `python -S g184_audit.py --two` replays the larger two-stage recurrent machine separately. Optional experiments can be regenerated in a separate working copy with `g184_research.py`, `g184_renew.py`, `g184_two.py` and `g184_audit.py --fair`. These rewrite evidence files. The full historical suite is not claimed as rerun. Read `genesis_1_84_report.md` for the exact scope and limitations. The founding kernel is unchanged; no reproductive fixed point yet.
