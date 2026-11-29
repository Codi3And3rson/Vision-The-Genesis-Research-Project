# Genesis Seed 0.55 — Native Late-Binding Carrier Relay

G-055 inherits the complete verified G-054 archive **byte for byte**, leaves the founding six interaction rules unchanged, and adds a native delay/relay study plus a restricted nine-agent same-wiring search.

## Findings

1. Two **different** symbol-specific nine-agent nets produce clean, native-born gamma or delta outputs at the **same observer port**. An initially active gamma–gamma relay can be scheduled last, connecting the already cleaned output to the observer after three upstream native rewrites. Only original `Universe.rewrite` is called after initialization.
2. The relay is **not triggered by cleanup**. It is active from initialization. Scheduling it first still yields the same terminal clean carrier in these examples. Consequently, this is a witness to an *available late-binding order*, not an autonomous cleanup-controlled gate or a reusable binary normalizer.
3. A separate exact **1,536-design** restricted insertion screen, testing both symbols at fixed wiring per design, finds 256 designs with correct native-born gamma and delta terminal outputs, 48 with gamma clean, 8 with delta clean, **none clean for both**. The search only covers its specified two-pair relay scaffold family; this is not a universal impossibility theorem.
4. No independent dormant downstream receiver is activated by the example. G-055 does not demonstrate fully composable NAND or XOR.

## Reproduction

From the extracted archive root with Python 3:

```bash
python g055_relay.py
python g055_screen.py
python -m unittest -q test_g055
python g055_verify_package.py --full
python g055_regressions.py
```

The complete six-group regression suite has **1,585 passing tests** (including 29 new tests). All 618 inherited files remain unchanged. The independent verifier checks 120 founding Python modules, SHA-256 hashes of every packaged file, and replays 52 archived native rewrites from 16 worlds. `--full` recomputes the experiment and 1,536-design search.

## Files added

- `g055_relay.py`: symbol-specific native delayed-dock constructions, early/late scheduler counterfactual, six wire cuts per symbol, 288 scheduling/relabeling checks.
- `g055_screen.py`: exact 1,536-design insertion survey, both binary initial symbol worlds.
- `g055_results.json`, `g055_screen.json`: raw machine-readable experimental evidence.
- `g055_truth_table.csv`, `g055_causal_trace.csv`: four baseline worlds and native-event traces.
- `test_g055.py`: 29 targeted tests.
- `g055_verify_package.py`: SHA-256 audit, native event replay and optional recomputation.
- `g055_regressions.py`, `G055_REGRESSION_*.log`, `G055_REGRESSION_SUMMARY.json`: six-group regression evidence.
- `genesis_0_55_report.md`: scientific construction and limitations.
- `G055_FILE_MANIFEST.json`: complete integrity manifest (excluding itself).

No runtime host graph insertion, removal, packet creation, or retargeting occurs in the original worlds. The host still chooses the initial net and rewrite scheduling.
