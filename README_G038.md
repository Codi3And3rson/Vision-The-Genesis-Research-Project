# Genesis Seed 0.38 — G-038 Terminal-State Normalization

**Result:** G-037's mixed-message principal-locked observations are mathematically non-normalizable by native rewrites at the same surviving receiver port. A complete bounded four-agent packet search found no all-four-word mutable decoder. No third-message capability demonstrated.

## Quick reproduction (Python standard library)

```bash
python -m unittest -v test_g038
python g038_verify_package.py
python g038_verify_package.py --full
python g038_verify_package.py --full --exhaustive --workers 4
```

`--full` recomputes the seeded smaller packet surveys and 168 relay variants. `--exhaustive` independently repeats all **285,568** four-agent packet experiments, distributed across the requested number of independent processes. An exhaustive run uses appreciable CPU. The default verifier checks source checksums, archived counts and replays the 12 native-rule controls without recomputing the entire expensive survey.

Full regression groups:

```bash
python -m unittest -q test_genesis test_explorer test_invariant test_resilience test_recovery test_functional test_contact test_exchange test_bridge test_assimilation test_g011 test_g012 test_g013 test_g014 test_g015 test_g016 test_g017 test_g018 test_g019 test_g020
python -m unittest -q test_g021 test_g022 test_g023 test_g024 test_g025 test_g026
python -m unittest -q test_g027 test_g028 test_g029 test_g030 test_g031 test_g032 test_g033 test_g034 test_g035 test_g036 test_g037 test_g038
```

## New files

- `g038_terminal.py` — exact terminal truth table; six-rule controls; packet alternatives and deterministic cohort scans.
- `g038_verify_package.py` — checksum and inheritance verification, native event replay, complete recomputation option.
- `test_g038.py` — targeted regression tests.
- `g038_exhaustive_*.json` — **eight** separate complete helper-triple design sweeps (35,696 designs each).
- `g038_results.json` — earlier 5,208 four-agent seeded/extension screen and 12 native controls.
- `g038_five_agent.json` — 20,000 seeded five-agent alternative packet experiments.
- `g038_relay_screen.json` — all 168 prebuilt two-relay configurations.
- `g038_release_results.json` — consolidated outcome and replayable native-rule control histories.
- `genesis_0_38_report.md` — mathematical lemma, methods, limitations, and next hypothesis.
- `SOURCE_INTEGRITY_0_37.json` — hashes of all 120 inherited Python modules.
- `G038_FILE_MANIFEST.json` — SHA-256 hashes of release contents, excluding the manifest itself.

## Exact scientific boundary

- Same **physical** receiver preserved, observed auxiliary port is connected to a principal: the connection cannot change by native rewrites alone.
- If a receiver is consumed, a new logical receiver is identified, or external circuitry detaches the connection, the lemma does not apply.
- Only the defined four-agent second-packet family was exhaustively enumerated; all other searches are bounded samples.
- Packet manufacture, source placement, first input preparation, both physical contacts, and diagnostic active-pair injection remain **host** operations. None are counted as native spontaneous behavior.
- No all-word third gate, persistent autonomous communication, independent intelligence, or life is claimed.
