# Genesis 1.33 (G-133)

Cumulative G-132 checkpoint; unchanged founding kernel. New C++ adaptive endpoint search, exact birth-flow cut accounting and SCC reduction, partitioned sixteen-event solver, and four native full-ancestry graph classes. Reproduce in a separate extracted copy because regenerated evidence will invalidate the checkpoint manifest. Python 3, C++17 compiler, NumPy, SciPy, NetworkX and libz3 required. No network needed.

- `python g133_verify_package.py` verifies the archive after extraction.
- `g++ -O3 -std=c++17 g133_search.cpp -o /tmp/g133search` then `/tmp/g133search 180 < g133_seeds.txt > g133_search_rows.txt 2> g133_search_stats.txt` reproduces the adaptive search.
- `python g133_components.py` independently verifies every labelled retained graph.
- `OPENBLAS_NUM_THREADS=1 python g133_strands.py` runs the smaller class exclusions and 26 partitioned strong-connectivity queries. UNKNOWN is inconclusive; timing may vary.
- `OPENBLAS_NUM_THREADS=1 python g133_realize.py` realizes four selected novel graph classes, using original native timing/geometry and replay routines.
- `python g133_check.py` checks birth-cut identity, native certificates and pinned symbolic controls.
- `python -m unittest -v test_g133` runs final regression tests.

See `genesis_1_33_report.md` for theorem, scope and limitations. The supplied JSONs are evidence; no human intervention is needed for the included tests. External mathematical review remains outstanding.
