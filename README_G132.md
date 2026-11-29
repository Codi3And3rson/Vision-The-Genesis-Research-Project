# Genesis 1.32 (G-132)

Cumulative G-131 checkpoint; generalized strand-length class synthesis and composition-derived endpoint search. Python 3, NumPy, SciPy, NetworkX and libz3 required. No internet required. Kernel unchanged.

- `python g132_verify_package.py` verifies immutable checkpoint. Reproduce in a separate extracted copy; output JSON changes invalidate the old manifest.
- `python g132_strands.py` runs the 25 abstract class queries (5s solver timeout each). `python g132_coveronly.py` checks the 12 A classes without annihilation ancestry requirement. UNKNOWN is inconclusive; runtime can change timeout outcomes.
- `python g132_expand.py search` then `python g132_expand.py realize` runs the five original neighborhoods and native timing/geometry checks.
- `python g132_refine.py` runs six follow-up neighborhoods and selected native queries. `python g132_final_expand.py` runs two adaptive neighborhoods and attempts only improvements.
- `python g132_check.py` independently verifies class counts, pinned controls, phase filtering and native causal evidence.
- `python -m unittest -v test_g132` executes the 12 regression checks.

Use `OPENBLAS_NUM_THREADS=1` if needed for parallel workers (Linux shell). Read `genesis_1_32_report.md` for scope, numerical findings, proof of class count and limitations. No inherited files are modified.
