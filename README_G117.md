# Genesis 1.17 — G-117

Read `genesis_1_17_report.md` for proofs, scope and limitations. Native serial gating is possible, but finite gate release into a mixed-cycle graph cannot suppress growth. Weakly fair unbounded execution is constructively certified for all three prior recurrence families. No native universally bounded active organization was found.

Verify the extracted archive before adding files:

```sh
python g117_verify_package.py
```

Reproduce in a working copy with Python 3 and NetworkX (inherited dependencies may include NumPy/SciPy):

```sh
python g117_gates.py audit
python g117_gates.py serial
python g117_gates.py screen
python g117_fair.py experiment
python g117_fair.py controls
python -m unittest -v test_g117 test_g115.G115.test_g086 test_g115.G115.test_g093
```

Evidence: `g117_audit.json`, `g117_serial.json`, `g117_screen.json`, `g117_experiment.json`, `g117_controls.json`, `g117_tests.txt`. All synthesis edits happen before execution. The kernel is unchanged.
