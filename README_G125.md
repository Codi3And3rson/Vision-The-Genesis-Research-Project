# Genesis 1.25 — G-125

Shared Compensation and Mixed-Source Coupling. See `genesis_1_25_report.md` for proofs, native controls, finite exclusions and limitations.

Verify a clean extraction: `python g125_verify_package.py`.

Reproduce in a separate working copy with Python 3, NetworkX and libz3 (inherited ctypes interface):

```sh
python g125_shared.py local
python g125_shared.py finite
python g125_gateway.py
python g125_shared.py search
python g125_extended.py remaining
python g125_extended.py larger
python g125_models.py
python -m unittest -v test_g125 test_g123.G123.test_transport_cycle test_g115.G115.test_g086 test_g115.G115.test_g093
```

The finite search was exhaustive over the 432 inherited base lifetime templates and their 3,456 one-extra-slot extensions, not all possible periodic graphs. SMT models are independently replayed through the unchanged kernel. Solver model ordering can vary across versions; verify semantic results rather than expecting identical model order across solver installations. No intrinsic bounded recurrent candidate has been established.
