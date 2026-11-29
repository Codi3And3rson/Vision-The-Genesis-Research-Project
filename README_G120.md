# Genesis 1.20 — G-120

Causal Phase Closure and Compensated Renewal Synthesis. See `genesis_1_20_report.md` for exact conditional population theorem, abstract matching, native search, and limitations. No new bounded native period established.

Verify in a clean extracted directory:

```sh
python g120_verify_package.py
```

Reproduce with Python 3, NetworkX and inherited dependencies (NumPy/SciPy where required):

```sh
python g120_compensation.py
python g120_native.py
python -m unittest -v test_g120 test_g115.G115.test_g086 test_g115.G115.test_g093
```

Evidence: `g120_compensation.json`, `g120_native.json`, `g120_tests.txt`. Reproduce in a working copy; test output timings can vary. The phase graph completion is abstract; actual native transitions exclusively use unchanged Universe.rewrite.
