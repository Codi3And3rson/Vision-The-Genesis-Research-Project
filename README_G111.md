# G-111 — Weighted active-core forest synthesis

Start with `genesis_1_11_report.md`. Founding kernel and all inherited files are unchanged. New: exact local passive-shedding formulas; exhaustive active-core synthesis through four agents; larger sampled forest survey; complete weighted quotient controls; native positive-cycle lift; exact linear-ranking obstruction.

Reproduce in a working copy (Python 3, NetworkX; NumPy/SciPy for ranking search):

- `python g111_forest.py 2 partial` (also 3 and 4).
- `python g111_forest.py 6 sample 600` (also 8, 12, 16).
- `python g111_validate.py replay` (also closures, ranking).
- `python g111_cycles.py`
- `python -m unittest -v test_g111`
- `python g111_verify_package.py` on the untouched distributed package.

G-112 is specified at the end of the report. No bounded renewable organization is claimed.
