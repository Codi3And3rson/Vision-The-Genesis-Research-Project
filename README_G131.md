# Genesis 1.31 (G-131)

Cumulative G-130 checkpoint plus endpoint-shape experiments, native closed/open witnesses, and solver-backed twelve-event tight-return class exclusion. Python 3, NumPy, SciPy, NetworkX and libz3 are required for full reproduction; no internet needed. Founding kernel unchanged.

- `python g131_verify_package.py` verifies the immutable checkpoint before regenerating evidence. Reproduction writes new G-131 JSON outputs; do this in a copy if retaining the original manifest.
- `python -m unittest -v test_g131` checks the 11 regression tests.
- `python g131_shapes.py` performs the local shape enumeration and inherited controls.
- `python g131_realize.py` runs paired-open native queries; `python g131_closed.py` runs the closed native queries.
- `python g131_path_solver.py base both 30000` (repeat for `long_g`, `long_d`, `long_mix`) reproduces nested path constraints. `python g131_direct.py base both 45000` (same modes) uses explicit strand variables. `python g131_lex.py long_g both 60000`, `python g131_lex.py long_g cover 60000`, `python g131_lex.py long_g none 20000` reproduce symmetry-reduced exceptional class queries. Timing-dependent UNKNOWN is not an UNSAT result.
- `python g131_solver.py ancestry 45000` (also `cover` and `both`) reproduces auxiliary base-class constraint checks.
- `python g131_check.py` verifies the native certificates and local relabeling controls (including the long_g positive control in g131_lex_long_g_none.json; the final regression suite checks all four pinned classes).

See `genesis_1_31_report.md` for the derivation, scope, limitations and next objective. No kernel or inherited evidence file was changed.
