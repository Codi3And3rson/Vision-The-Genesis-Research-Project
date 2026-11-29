# Genesis 1.15 — G-115

Read `genesis_1_15_report.md`. Three exact connected four-step zero-shedding periods were found, each with a competing certified unbounded-growth path. No universal boundedness or autonomous inhabitant claimed.

Verify the original extracted archive before modifying it:

```sh
python g115_verify_package.py
```

Reproduce in a working copy with Python 3 and NetworkX (inherited regressions may require NumPy/SciPy):

```sh
python g115_polynomial.py
python g115_species.py
python g115_period.py
python g115_fresh.py
python g115_seed.py
python g115_certify.py
python -m unittest -v test_g115 test_g115_certificates
```

Evidence: `g115_polynomial.json`, `g115_species.json`, `g115_period.json`, `g115_fresh.json`, `g115_seed.json`, `g115_certificates.json`, `g115_tests.txt`. The founding kernel is unchanged. Certificate traces contain exact native states and explicit vertex correspondence, with an alternative growth path from each cycle state. No network or human-side execution needed for these experiments.
