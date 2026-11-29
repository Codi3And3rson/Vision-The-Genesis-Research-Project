# Genesis G-208 — Native Readiness Renewal Probe

One native gate protects the second input but consumes its own collector/gate support. Changing one gate member to delta produces a counterexample to readiness protection. Self-renewal remains open; these results concern the specific prepared graphs, whose first and second input protocols differ.

From the package root, using Python and its standard library:

```powershell
python -S g208_probe.py
python -S -m unittest -v test_g208_probe test_genesis
```

The probe checks the founding kernel hash and regenerates only `g208_probe.json`. Run without `-O`, since checks use assertions. Five focused tests and eleven existing kernel/archive tests pass. The retained evidence comprises five complete baseline paths and one repair counterexample prefix, totaling 24 event records including repeated prefixes.

See [genesis_2_08_report.md](genesis_2_08_report.md) for the hypothesis, literature connection, material bound, protocol limitation, and next design requirement. `g208_validation.json` records the reproduction and inherited-file hash checks. This small probe adds no general certificate framework. Earlier exact-inventory package verifiers describe their own releases and will reject later G-208 additions; inherited G-207 files were checked against their manifest hashes directly.
