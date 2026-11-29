# Genesis 1.26 — G-126

Slack-Budget Shared Return and Mixed-Component Synthesis. See `genesis_1_26_report.md` for the ancestral handshake and propagation proofs, exhaustive finite phase-slot exclusion, and first periodic return witness.

Verify clean extraction with `python g126_verify_package.py`.

Reproduce in a separate working copy with Python 3, NumPy, NetworkX, libz3 (inherited ctypes solver) and a C++ compiler for the independent audit:

```sh
python g126_slack.py local
python g126_slack.py search
python g126_combine.py
python g126_handshake.py controls
python g126_handshake.py catalogue
python g126_handshake.py target
python g126_full.py
python g126_finite.py
python g126_propagation.py
python g126_phase_check.py
g++ -O3 g126_phase.cpp -o /tmp/g126_phase
/tmp/g126_phase
python g126_witness.py
python -m unittest -v test_g126 test_g123.G123.test_transport_cycle test_g115.G115.test_g086 test_g115.G115.test_g093
```

The full target sweep has 1,295 queries and takes longer than a small unit test. The unit tests recompute both exhaustive phase-slot enumerations, native replay and selected SMT queries, not every SMT query. Solver model order can vary across installations; validate semantic outcomes. The native kernel is unchanged. The new witness is periodically recurrent and returns two annihilation labels to creation, but unrestricted population is unbounded. The exact finite phase-slot exclusion applies to M=2/4, single direct return target and finite lifetimes, not arbitrary longer or multiple-entry periods.
