# Genesis 1.23 — G-123

Finite-Lifetime Causal Routing and Compensated Period Search. See `genesis_1_23_report.md` for the nonbranching wire-routing lemma, exact cyclic symbolic provenance, birth-to-consumption theorem, 154 finite template exclusions, native controls and limitations.

Verify clean extraction: `python g123_verify_package.py`.

Reproduce in a separate working copy with Python 3, NetworkX and inherited dependencies, plus native Z3 shared library discoverable by `ctypes.util.find_library('z3')`. Solver processes are observers, not kernel changes. Selected SAT models may differ across solver versions.

```sh
python g123_experiment.py controls
python g123_experiment.py
python g123_return.py
python g123_flow.py
python g123_replay.py
python -m unittest -v test_g123 test_g115.G115.test_g086 test_g115.G115.test_g093
```

Evidence: `g123_controls.json`, `g123_search.json`, `g123_return.json`, `g123_flow.json`, `g123_replay.json`, `g123_tests.txt`. No universally bounded recurrent candidate emerged. Solver-backed results are not externally peer reviewed.
