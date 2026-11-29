# G-110 — Critical defect-balanced renewal

Start with `genesis_1_10_report.md`. The original kernel is unchanged. New results: explicit critical synthesis, exact restricted closures, a counterexample to strict linear ranking, principal-dependency passive projection, and a weighted active-core quotient that tracks shed permanent material.

Reproduction from this directory (Python 3 with NetworkX):

- `python g110_critical.py 8 0 500` (repeat J=1,2; n=6,12,16 use 600 attempts)
- `python g110_audit.py replay`; `python g110_audit.py critical`; `python g110_audit.py neutral`; `python g110_audit.py classify`
- `python g110_inverse.py`; `python g110_passive.py`; `python g110_weighted.py`; `python g110_supplement.py`
- `python -m unittest -v test_g110` (split batches if necessary)
- `python g110_verify_package.py` on the original distributed package.

The supplemental inverse classifications and closure are regenerated within `g110_supplement.py` for comparison. The small weighted control results are independently reproduced in `test_g110`. Work in a copy when regenerating manifest-protected outputs. No kernel rule or execution scheduler was altered.
