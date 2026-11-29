# Genesis 1.18 — G-118

Cycle-Free Causal Renewal. See `genesis_1_18_report.md` for mathematical proofs, experiment counts, limitations and next objective. No universally bounded active organization was discovered. The native kernel is unchanged.

Verify the extracted archive before changing anything:

```sh
python g118_verify_package.py
```

Reproduce in a working copy with Python 3 and NetworkX (inherited modules may require NumPy/SciPy):

```sh
python g118_cycle.py survey
python g118_cycle.py closures
python g118_fair.py
python g118_macro.py experiment
python g118_macro.py replay
python -m unittest -v test_g118 test_g115.G115.test_g086 test_g115.G115.test_g093
```

Evidence files: `g118_survey.json`, `g118_closures.json`, `g118_fair.json`, `g118_experiment.json`, `g118_replay.json`, `g118_tests.txt`. The survey and closure data contain replayable initial states and native traces. Gate synthesis only changes initial conditions. All native execution uses `Universe.rewrite`.
