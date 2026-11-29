# Genesis G-210 — Native Helper Production and Readiness

The two-loop candidate reconstructs both roles from identical two-delta packets without a gamma-helper bank. Every first-release ordering nevertheless enables the next input before the replacements are ready. Disabling the old helper still permits release, so it is not an effective readiness barrier in this architecture.

Run from the package root using Python and its standard library:

```powershell
python -S g210_probe.py
python -S -m unittest -v test_g210_probe test_genesis
```

Run without `-O`, since checks use assertions. The probe checks the founding kernel hash and writes only `g210_probe.json`. It reuses the G-207 interface matcher and G-209 native-event helper. Seven focused tests and eleven existing kernel/archive tests pass.

The retained evidence consists of eight isolated-cycle paths, five first-release prefixes, two helper-disabled prefixes, one zero-event blocked control, and one explicitly chosen three-cycle witness: 76 event records including repeated prefixes. The witness's delayed consumption does not erase its premature enabled states.

See [genesis_2_10_report.md](genesis_2_10_report.md) for the changed helper architecture, exact packet interface, timing failure, resource ledger, and scope. `g210_validation.json` records reproduction and inherited artifact checks; `g210_tests.txt` contains the test output. Earlier exact-inventory release verifiers reject later additions, so inherited files are checked against their recorded hashes directly.
