# Genesis Seed 0.42 — G-042 Open-Loop Gate Addressing and Fixed-Dock Boundary

**Outcome: limited positive / sharply bounded physical obstruction.** A host-side FIFO uses *only public gamma/delta history and deterministic native ID allocation* to derive the next native-born gate address from the five-agent G-041 seed. **No live internal-graph search** selects the contact. The host still computes and contacts a different physical agent at every stage: **this is not autonomous native routing or a fixed reusable physical dock.**

The same 100-gamma continuation and **110 of 256** complete eight-message binary histories were reproduced by the open-loop controller. A separate 3,056-design restricted survey and an exact single-free-port argument identify why the straightforward fixed-port protocol cannot deliver persistent, reusable, host-free memory under the unchanged six rules.

**Regression:** 933/933 passed (330 early, 143 middle, 460 recent, including 43 G-042 tests). The inherited SQLite regression family emitted non-fatal unclosed-connection warnings.

## Run from extracted ZIP

```bash
python -m unittest -v test_g042
python g042_verify_package.py
python g042_verify_package.py --full
python g042_address.py
python g042_boundary.py
```

`--full` reruns all G-042 experiments and checksums. Default verifier checks inherited G-041 and founding source files and independently replays the new native event traces. Full historical regressions are available via the instructions in previous README files.

## New G-042 files

- `g042_address.py` — mathematical FIFO address schedule, actual native execution, all eight-bit histories, scheduler probes, and numeric relabeling control.
- `g042_boundary.py` — exact same-free-port physical contact controls, exhaustive bounded auxiliary packet survey, and 32 preactivated gamma packet pulses showing a false communication positive.
- `g042_address_results.json` — open-loop trace, 40-gamma native trace, 100-input summary, all binary counts and scheduler data.
- `g042_boundary_results.json` — 3,056-design two-symbol survey, principal control and 32 independently replayable auxiliary packet pulses.
- `g042_verify_package.py` — independent SHA-256 verification, inherited source comparison and original-rule event replay.
- `test_g042.py` — focused unit and regression checks.
- `genesis_0_42_report.md` — formal protocol obstruction, conditions, precise scope, evidence and G-043 hypothesis.
- `G042_FILE_MANIFEST.json` — SHA-256 of all release files, excluding itself.

**Scientific limits:** External message manufacture and contact are unchanged. The FIFO is host-side. Names are not intrinsic and relabeling breaks the numeric controller unless it is re-enrolled. The fixed receiver observes only the first bit. Binary runs with too many delta contacts exhaust the bank. Neither native self-routing, persistent whole-history memory nor unlimited communication is demonstrated.
