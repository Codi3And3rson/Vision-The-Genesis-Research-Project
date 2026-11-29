# Genesis Seed 0.54 — Physical Message Normalization

This release inherits the complete, unchanged Genesis Seed 0.53 research archive and adds **G-054**: native cleaning of fresh gamma and delta outputs, an asymmetric same-wiring binary transducer, a local port-locking lemma, and a restricted seven-agent topology screen.

## Main finding

- **Native physical isolation exists for either kind separately.** Two seven-agent, topology-specific circuits each emit a new carrier with an unchanged dock connection at the output principal and *both auxiliary ports free* after three native rewrites.
- **Fixed-wiring two-value carrier generation is demonstrated but not fully cleaned.** Changing only one original agent kind produces gamma or delta natively at one physical dock. Gamma has two free auxiliaries; delta has two principal-linked auxiliary dependencies.
- A restricted search of 7,424 designs finds 616 with correct native-born principal outputs in both worlds, of which 36 clean gamma but none clean both values.
- This is not a demonstration of an isolated reusable NAND module, native XOR, unrestricted message normalization, or autonomous external communication.

## Reproduce

Run from the extracted root directory with Python 3:

```bash
python g054_physical.py
python g054_screen.py
python -m unittest -q test_g054
python g054_verify_package.py --full
```

`g054_physical.py` regenerates the 16-world evidence and robustness panel. `g054_screen.py` deterministically recomputes the bounded enumeration. The release verifier replays native event histories, checks the release manifest and inherited G-053 source hashes, and recomputes both experiments when `--full` is supplied. Run `python g054_regressions.py` for all inherited and new tests in six disjoint groups.

## New files

- `g054_physical.py` — two signal-specific clean-carrier constructions, a common-wiring binary variant, native event histories, robustness and initiation-cut controls.
- `g054_screen.py` — exact 7,424-candidate restricted topology screen.
- `g054_results.json` — reproducible 16-world history and counterfactual archive.
- `g054_screen.json` — search counts, search scope and selected examples.
- `g054_truth_table.csv` — four baseline physical-output cases.
- `g054_causal_trace.csv` — 17 baseline native events; all 42 baseline-and-control events are in the JSON file.
- `test_g054.py` — 62 targeted unit tests.
- `g054_verify_package.py` — clean-directory full verification and event-by-event replay.
- `g054_regressions.py`, `G054_REGRESSION_SUMMARY.json` and group logs — complete grouped regression evidence.
- `genesis_0_54_report.md` — construction, local theorem, causal controls and limits.
- `G054_FILE_MANIFEST.json` — SHA-256 file list for complete archive, excluding itself.

All initial wiring is predeclared. Native-only baseline execution invokes the original kernel's `Universe.rewrite` without runtime host allocation, attachment, disconnection or graph editing. The host remains responsible for initialization, scheduling, and readout.
