# Genesis 1.22 — G-122

Multi-Period Lifetime and Compensated Boundary Synthesis. See `genesis_1_22_report.md` for the lifetime decomposition, permanent-scaffold projection theorem, finite solver scope, 34 new connected recurrence witnesses and limitations.

Verify clean extraction: `python g122_verify_package.py`.

Reproduce in a separate working copy with Python 3, NetworkX and inherited dependencies, and the native Z3 shared library discoverable by `ctypes.util.find_library('z3')` (see README_G121). Solver processes are observers, not part of the kernel. Model choices may differ across solver versions, so specific witness counts from single-model sampling may differ.

```sh
python g122_lifetimes.py
python g122_lineage.py
python g122_near.py
python g122_scaffold.py
python g122_scaffold_stress.py
python -m unittest -v test_g122 test_g121.G121.test_template_coverage test_g115.G115.test_g086 test_g115.G115.test_g093
```

Evidence: `g122_lifetimes.json`, `g122_lineage.json`, `g122_near.json`, `g122_scaffold.json`, `g122_scaffold_stress.json`, `g122_tests.txt`. The research is solver-backed and native-replayed, not externally peer reviewed. No universally bounded recurrent organization was found.
