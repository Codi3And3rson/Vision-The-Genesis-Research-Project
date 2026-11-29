# Genesis G-140

Phase-invariant reachable population-composition fingerprints and native serial integration. The founding kernel is unchanged. The observer computes exact invariants, but a native readout of those invariants remains unresolved.

## Quick reproduction

Extract the archive and run `python g140_demo.py`. This uses only the Python standard library and founding kernel. It checks matching certificates and native attaining executions distinguishing parent 72 (minimum gamma+2delta=19) from parent 371 (20), and replays three parent-coupled constructions with 2,048 random native continuation interactions each.

## Evidence

- `g140_fingerprint.py/json`: 32 primitive support directions, all 144 phase shifts, 1,272 native attainment certificates.
- `g140_reorder.py/json`: 40 re-rooted randomly reordered frontiers and 360 native extrema.
- `g140_hull.py/json`: exact reachable-population convex hulls, all vertices and facet certificates.
- `g140_integrate.py/json`: two-stage relay truth table, survey, 38 native roots.
- `g140_chain.py/json`: three- and four-stage survey, 53 native roots, all 28 local words across the two experiments, stage-blocking interventions.
- `g140_seed_build.py`, `g140_seed.json`, `g140_demo.py`, `g140_demo.txt`: compact demonstration and result.
- `test_g140.py`, `g140_tests.txt`: independent support-certificate checks and regression tests.
- `genesis_1_40_report.md`: proof and precise scope.

Full experiments use NetworkX, NumPy, SciPy and inherited observer modules. For byte-for-byte preservation of the archive, run generating scripts in a separate copy:

```
python g140_verify_package.py
python -m unittest test_g134 test_g135 test_g136 test_g137 test_g138 test_g139 test_g140
python g140_fingerprint.py
python g140_reorder.py
python g140_hull.py
python g140_integrate.py
python g140_chain.py
python g140_seed_build.py
python g140_demo.py
```

The exact convex hull is not the full discrete state set. All five parents can drive either two-tap parity output; the source positions are externally prepared. Native fingerprint recognition, reproduction and inheritance are not demonstrated.
