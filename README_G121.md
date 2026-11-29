# Genesis 1.21 — G-121

Native Compensation Realizability and Periodic Boundary Constraints. See `genesis_1_21_report.md` for the exact wire equations, finite template scope, 20 connected recurrence topologies and the mixed-cycle-free exclusion. No intrinsic bounded renewal discovered.

Verify in a clean extracted directory:

```sh
python g121_verify_package.py
```

Reproduce in a separate working copy with Python 3, NetworkX and inherited dependencies, and the Z3 native shared library accessible to `ctypes.util.find_library('z3')` (tested with Linux libz3 4.13.3.0). The solver is an external observer, not part of the Genesis kernel. On other platforms the loader may need the correct shared-library path; no platform-specific bundled binaries are included.

```sh
python g121_slots.py
python g121_models.py
python g121_extended.py
python g121_brute.py
python -m unittest -v test_g121 test_g115.G115.test_g086 test_g115.G115.test_g093
```

Evidence: `g121_slots.json` (432 base templates), `g121_models.json` (all-model counts and unique witnesses), `g121_extended.json` (3,456 delayed templates, repeat and growth certificates, pinned controls), `g121_brute.json` (native matching cross-check), `g121_tests.txt` (initial assertion failure and corrected final pass). Timing and solver model ordering may differ across library versions. Results are finite-class, not universal impossibility proofs.
