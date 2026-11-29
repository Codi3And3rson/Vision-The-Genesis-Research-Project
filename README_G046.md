# Genesis Seed 0.46 — G-046: A Fixed-Physical-Port Boundary

**Result:** The strict permanently reusable physical `(agent ID, port index)` dock cannot causally write into a dormant preexisting seed under the specified standard contact protocol while its owner survives. This is established by a native-rule graph-separation argument, and corroborated by a bounded complete **15,936-design / 31,872-trial** survey. The founding rules, inherited G-045 release and previous 120 original Python modules are unchanged. No autonomous binary fixed-dock service is claimed.

## Reproduce (Python standard library)

```bash
python -m unittest -q test_g046
python g046_verify_package.py
python g046_verify_package.py --full
python g046_boundary.py
python g045_verify_package.py
```

`--full` recomputes all 31,872 individual symbol trials from the inherited kernel. The default verifier checks the release SHA-256 manifest, checks the inherited G-045 source/file hashes, independently replays the archived witness events and 64 fixed-port pulses, and verifies archived counts.

### Inherited regression groups

```bash
python -m unittest -q test_genesis test_explorer test_invariant test_resilience test_recovery test_functional test_contact test_exchange test_bridge test_assimilation test_g011 test_g012 test_g013 test_g014 test_g015 test_g016 test_g017 test_g018 test_g019 test_g020
python -m unittest -q test_g021 test_g022 test_g023 test_g024 test_g025 test_g026
python -m unittest -q test_g027 test_g028 test_g029 test_g030 test_g031 test_g032
python -m unittest -q test_g033 test_g034 test_g035 test_g036 test_g037 test_g038
python -m unittest -q test_g039 test_g040 test_g041 test_g042 test_g043 test_g044 test_g045 test_g046
```

**Regressions:** 1,129 / 1,129 passed across five disjoint groups; the new G-046 group adds 25 tests. See `G046_REGRESSION_SUMMARY.json` and the stored group logs.

## New release files

- `g046_boundary.py`: formal protocol implementations, eight exhaustive bounded packet families, native-event witnesses, no-input clock controls, fixed-dock unary repeat, G-045 moving-gate contrast.
- `test_g046.py`: targeted source-level unit and negative/tamper tests.
- `g046_verify_package.py`: independent host-action reconstruction, native rewrite replay, checksums and optional full recomputation.
- `g046_boundary_results.json`: reproducible counts, selected event histories, clock and repeated-activity controls.
- `g046_survey_table.csv`: numerical cohort summaries.
- `genesis_0_46_report.md`: separation lemma, scope, complete survey, results, limitations and G-047 proposal.
- `G046_FILE_MANIFEST.json`: release SHA-256 map, excluding the manifest itself.
- `run_g046_regressions.py`, `G046_REGRESSION_SUMMARY.json`, and `G046_REGRESSION_*.log`: executable grouped regression runner and recorded output.

## Limitation and next question

The no-go concerns the **same physical port** of a surviving agent in a quiescent original seed. It does not prohibit an interface whose *logical* identity persists as physical owners change. Such an interface would need to be realized explicitly, or any extra host/environment boundary semantics must be identified as such. G-047 should test that distinction rather than present a moving host-chosen contact as native autonomy.
