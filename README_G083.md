# G-083 — Dormant activation of coupled completion

Run from this directory with Python 3:

```
python g083_dormant.py carrier 6000
python g083_dormant.py direct 1000 32
python g083_obstruction.py
python -m unittest -v test_g083 test_g082.TestG082.test_inverse_two_wire_roundtrip test_g082.TestG082.test_inverse_commutation test_g082.TestG082.test_trace_replay
```

The archive was built from unmodified G-082. The two result files contain candidate initial graphs, fixture IDs, deterministic trace and optional branching audit. The carrier result predates adding the informational `base_rows` summary field; regenerating it adds that field (16), without changing the seed or candidate-generation logic. Test the package integrity before rerunning scripts, which regenerate result files. See the report for the conditional first-generation obstruction and explicit limitations.
