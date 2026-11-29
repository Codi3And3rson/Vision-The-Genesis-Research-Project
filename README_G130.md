# Genesis 1.30 — G-130

Endpoint-Constrained Defect Routing and Native Compensation Realization. See `genesis_1_30_report.md` for proof, scope, outcomes and limitations.

Verify clean extraction: `python g130_verify_package.py`.

Reproduce in a separate working copy, with Python 3, NetworkX, NumPy, SciPy, libz3 and inherited dependencies:

```sh
python g130_endpoints.py
python g130_construct.py
python g130_universal.py
OPENBLAS_NUM_THREADS=1 python g130_timing.py
python g130_verify_routes.py
python -m unittest -v test_g130
```

Solver model choice and MILP tie breaking may vary with library versions. Archived timing evidence was generated using the archived relaxed shape in `g130_universal.json`; retain that file to reproduce the identical experiment. The full-ancestry universal query can return UNKNOWN at its budget; this is not an impossibility result. Thirteen native witnesses (ten distinct canonical initial graphs) have two renewable entries, but positive causal gain G=6. No intrinsic bounded nontermination found. Kernel unchanged.
