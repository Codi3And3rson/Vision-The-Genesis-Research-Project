# Genesis G-206 — A Second Native Input Without External Rewiring

G-206 tests a preloaded second input in the residual structure of the same
extracted module. A native gamma-gamma gate releases it after the first output.
All inputs, gates, and connections exist before execution; only the unchanged
kernel rewrites the graph afterwards.

Run from the package root with Python 3.10+ and the standard library:

```powershell
python -S g206_verify_package.py
python -S g206_demo.py
python -S -m unittest test_g206 test_g206_controls test_g205 test_g205_controls test_g205_routing test_g204 test_genesis
```

Regenerate evidence and replay the independent certificates:

```powershell
python -S g206_research.py
python -S g206_audit.py
python -S g206_verify_package.py
```

The research and audit commands write only their respective G-206 JSON files.
They resolve data paths relative to their scripts. Do not use Python `-O`, which
disables certificate assertions. The demo reads the retained audit summary.

See [genesis_2_06_report.md](genesis_2_06_report.md) for results and definitions.
`g206_validation.json` records reproducibility hashes and test results;
`g206_tests.txt` and `g206_demo.txt` retain the transcripts. The G-206 manifest
verifies every inherited G-205 byte as well as the new artifacts.
The recorded combined suite passed 68 tests; both evidence files reproduced
byte-for-byte in two fresh generations.

Second inputs enter a different original boundary. Sequential residual
processing is distinguished from processing another prepared module copy,
same-port reuse, restoration of a labelled interface, and autonomous renewal.
The experiment supports finite sequential processing; it does not establish
an indefinitely reusable module.
