# Genesis Seed 1.35 (G-135)

Cumulative checkpoint. The founding kernel and all inherited artifacts are unchanged.

Run from the extracted archive directory:

```
python g135_verify_package.py
python -m unittest test_g135 test_g134
```

Full evidence regeneration (existing research dependencies NumPy, SciPy, NetworkX and inherited solver runtime are required for these scripts):

```
python g135_certify.py
python g135_identity.py
python g135_rewire.py
python g135_mutants.py
python g135_mutant_verify.py
python g135_optimize.py
```

These regenerate the corresponding evidence files; regenerate the manifest only if deliberately creating a new checkpoint. Verify the original archive before regeneration. The G-134 standard-library demo remains available (`python g134_demo.py`).

Key artifacts:
- `genesis_1_35_report.md`: proof arguments, experiments and limitations.
- `g135_extrema.json`: 24 independent min/max certificates and native sequences.
- `g135_identity.json`: 96 exact reconvergence trials.
- `g135_injury.json`: 336 deletion certificates and terminal outcomes.
- `g135_rewire.json`: exhaustive labelled single-switch catalogue and traces.
- `g135_mutants.json`, `g135_mutant_verify.json`: four bounded rewiring descendants and certificates.
- `g135_optimize.json`: 64 timing screens and four verified new witnesses.
- `g135_tests.txt`: regression output.

All root bounds for rewired mutants are conservative; the recurrent-entry maxima are exact. All claims remain conditional on the inherited mathematical event-cofinality and causal-provenance theorems. No claim of reproduction or intelligence.
