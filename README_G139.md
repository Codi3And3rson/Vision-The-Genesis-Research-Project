# Genesis G-139

Parent-event-controlled native pairing transfer and earlier signal activation. The founding kernel is unchanged. This is not phase-invariant inheritance.

## Quick reproduction

Extract the cumulative ZIP. From its root run `python g139_demo.py` (standard library only). The three stored examples test direct delta and gamma outputs from the same reduced parent and an earlier-attachment gamma case. Each runs 4,096 additional native interactions.

## Evidence

- `g139_coupling.py/json`: 80 direct coupling roots, local truth table, finite event-ideal and delayed-order checks, blocked-signal intervention.
- `g139_future.py/json`: 22 earlier-attachment roots with 4–22 parental prerequisite events.
- `g139_search.py/json`: 1,046 matched auxiliary-wire interventions, full selected native prefixes, growth pumps.
- `g139_seed.json`, `g139_demo.py`, `g139_demo.txt`: three standalone witnesses.
- `test_g139.py`, `g139_tests.txt`: nine new regression tests and inherited G-134–138 tests.
- `genesis_1_39_report.md`: proofs, experimental results, caveats and next objective.

Full experiments use inherited NetworkX, NumPy, SciPy and earlier observer modules. Reproduce to a separate copy if maintaining the archive's byte-for-byte manifest:

```
python g139_verify_package.py
python -m unittest test_g134 test_g135 test_g136 test_g137 test_g138 test_g139
python g139_search.py
python g139_coupling.py
python g139_future.py
```

The direct experiment uses native gate species as a phase-dependent signal. Both species occur in each tested parent; this cannot be treated as an identity-invariant hereditary bit. Resource wiring, parent tap placement, and relay agents are prepared externally. The population bounds are conservative at the prepared root. See the report for exact scope.
