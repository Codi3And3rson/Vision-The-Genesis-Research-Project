# Genesis Seed 1.56 — G-156

This cumulative research checkpoint preserves the G-155 archive and unchanged founding Genesis kernel. It introduces outgoing birth-lineage closure, stronger all-born daughter construction lower bounds, and a productive lifetime-skeleton rejection method. **No productive returning emitter was found.**

Extract the ZIP into a new folder, open PowerShell in that folder, then run:

```powershell
python g156_verify_package.py
python g156_demo.py
python -m unittest test_g156
```

These commands use Python's standard library. The demo independently calculates the five daughter bounds, executes a native recurrence control, audits an inherited native fission control, and reproduces one rejected productive skeleton. A native recurrence control is not a productive emitter.

Research files:
- `genesis_1_56_report.md`: proofs, assumptions, complete experimental accounting and next objective.
- `g156_skeleton.py/.json`: retained 6000 prescribed-target event skeletons and monotone partial-strand filter.
- `g156_small.py/.json`: exhaustive three-event template class and sampled larger output-agnostic templates.
- `g156_closure.py/.json`: sibling closure and directed admission sweeps.
- `g156_lineage.py/.json`: principal trapping, exact partition bounds, constrained allocation sweeps.
- `g156_alt.py`, `g156_verify.py/.json`: independent endpoint-chasing rejection audit, recurrence controls and delay variants.
- `g156_bounds_verify.py/.json`: independent bound feasibility calculation and native lineage audit.
- `g156_demo.py/.txt`, `test_g156.py`, `g156_tests.txt`: reproduction and test evidence.

The full research sweeps are deterministic seeded experiments. Running scripts writes their respective JSON outputs, so use a separate extracted working copy for regenerating evidence; the manifest verifier checks the original exact archived files. Run the inherited regression suite with `python -m unittest test_g134 test_g135 ... test_g155 test_g156` (expand the module list; the ellipsis is illustrative).

Next objective: G-157, inverse daughter-port synthesis and annihilation-pair closure.
