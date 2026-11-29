# Genesis G-212 — Exhaustive Native Safety and Liveness

All six uniform gate-copy port assignments are exhaustively explored with every native active pair enabled. Four permit premature next-packet activity. Two make the next packet inaccessible, but also prevent renewal and progress. None is both safe and live. A separate internal-blocker insertion has a two-event counterexample.

Run from the package root with Python and its standard library:

```powershell
python -S g212_probe.py
python -S -m unittest -v test_g212 test_genesis
```

Run without `-O`, since checks use assertions. The probe checks the founding kernel hash and regenerates only `g212_evidence.json` and `g212_graphs.json`. The test suite reads that graph archive and independently reconstructs every edge. Seven focused tests and eleven kernel/archive tests pass.

The complete archive contains 8,015 states and 26,565 transitions, representing 8,951,394,224 maximal schedules across six initial graphs. No exploration or kernel resource bound is reached. No scheduler filter or runtime rewiring is used. Admission history is observational; legitimate input processing after renewal is not mistaken for a new readiness violation.

See [genesis_2_12_report.md](genesis_2_12_report.md) for the full results, two proven local arguments, safety/liveness distinction, preserved counterexamples, and limits. `g212_graphs.json` preserves all native histories compactly; `g212_evidence.json` supplies summaries and explicit witnesses. `g212_validation.json` records reproduction and inherited artifact checks. Earlier exact-inventory release verifiers reject later additions, so inherited files are compared to their recorded hashes directly.
