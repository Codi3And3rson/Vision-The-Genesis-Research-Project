# Genesis 0.73 — Regenerative collector interface
Partial local synthesis, no integrated collector reuse yet. See `genesis_0_73_report.md` for scope, exact witness, results and limitations.

- `python -m unittest test_g073 -v`: reproduce local witness/control and inherited baseline checks.
- `python g073_collectors.py`: rerun the full labeled candidate screen and audits; regenerates `g073_results.json` (will require regenerating the manifest if any file bytes change).
- `python g073_verify_package.py`: verify cumulative archive integrity before experiments.

G-072 remains the end-to-end baseline. G-074 targets delayed active output exposure and repeated collector interface.
