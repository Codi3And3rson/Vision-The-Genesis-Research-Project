# Genesis G-207 — Exact Same-Interface Restoration and Reuse

G-207 tests the stricter condition left open by G-206: restore the complete
module at the same labelled input slot, reuse it for a second prepared input,
and spend no unused original module cells or prepared support circuitry during
the second operation. The founding kernel and inherited files are unchanged.

Run from the package root with Python 3.10+ and the standard library:

```powershell
python -S g207_verify_package.py
python -S g207_demo.py
python -S -m unittest test_g207 test_g207_controls test_genesis
```

Regenerate the evidence and replay its audit:

```powershell
python -S g207_research.py
python -S g207_audit.py
python -S g207_verify_package.py
```

Research and audit resolve paths relative to their scripts and write only their
own G-207 JSON artifacts. Run without `-O`: certificate checks use assertions.
The demo reads the audited summary. The manifest binds the source artifacts and
kernel; `g207_validation.json` records reproduction hashes and test results.
The targeted suite passed 41 tests; two fresh evidence generations matched
byte-for-byte. All 2,926 inherited manifest entries were preserved.

The sampled G-204 modules show no exact restoration in the tested continuation
contexts, before or after passive normalization. A separate inherited G-066
one-agent loop control does regenerate the same interface under selected native
schedules. Its second input can become enabled too early, so this is not
schedule-independent causal readiness. No sampled module is promoted to a
reusable service on the strength of that separate control.

See [genesis_2_07_report.md](genesis_2_07_report.md) for the contract, scope,
material ledger, results, scheduling limitation, and next experimental question.
