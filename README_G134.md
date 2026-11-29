# Genesis 1.34 — G-134

The primary witness in `g134_seed.json` is a 14-agent connected native binary graph, with a 16-event exact fair period and a mathematically certified unrestricted maximum of 76 agents. See `genesis_1_34_report.md` for the proof and scope. No kernel changes.

## Minimal reproduction (Python standard library only)

Extract the cumulative archive to a fresh directory, then run:

```
python g134_demo.py
```

Expected: 64 reference periods, reference peak 30, certified and attained maximum 76, 10,000 random native rewrites with peak 54 (same seed). The flow certificate is checked independently and the original kernel executes both recurrence and attainment. Optional `--periods` and `--random-steps` control finite run length. Physical fuel is finite.

## Integrity and regression

```
python g134_verify_package.py
python -m unittest -v test_g134 test_g133
```

Full research dependencies follow the inherited project (NetworkX, NumPy, SciPy, Z3 shared-library solver wrapper, C++17 compiler). The standard-library demo needs none of these. From archive root, optional full experiments: `python g134_solver.py`, `python g134_realize.py`, `python g134_verify.py`, `python g134_native_closure.py`. Solver timings and generated witnesses can vary; archived exact certificates are the stable reproduction target. Compile `g134_frontier.cpp` with C++17 and feed `g134_frontier_input.txt` on stdin. This enumerates normalized phase-prefix count vectors, not all event-identity orderings. The optional constructive sweep (`g134_construct.cpp`) is negative and sampled; see archived stats.

Key evidence: `g134_seed.json`, `g134_realize.json`, `g134_verify.json`, `g134_solver.json`, `g134_frontier.txt`, `g134_native_closure.json`, `g134_demo.txt`, `g134_tests.txt`.
