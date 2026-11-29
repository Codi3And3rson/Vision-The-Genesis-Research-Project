# Genesis G-209 — Identical-Input Readiness Probe

Three identical delta/gamma packets safely regenerate the gamma core in all eight schedules. Their gamma helpers are consumed one per cycle. Including those helpers in the complete protector reveals a prepared support bank, so the requested self-renewal condition fails. A uniform delta/delta variant enables the next input too early.

Run from the package root with Python and its standard library:

```powershell
python -S g209_probe.py
python -S -m unittest -v test_g209_probe test_genesis
```

Run without `-O`, because checks use assertions. The probe checks the founding kernel hash and writes only `g209_probe.json`. It reuses the existing G-207 exact interface matcher. Seven focused tests and eleven kernel/archive tests pass. The retained evidence has 78 event records, including repeated prefixes across complete paths.

[genesis_2_09_report.md](genesis_2_09_report.md) describes the identical packet contract, two reuse boundaries, whole-helper accounting, counterexamples, and functional limitation: the dimer protocol consumes its packets without a separate output. `g209_validation.json` records reproduction and inherited-file integrity checks. Earlier exact-inventory verifiers describe earlier releases and reject later additions; inherited artifacts were compared to their recorded hashes directly.
