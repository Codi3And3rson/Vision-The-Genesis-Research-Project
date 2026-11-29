# G-034 — Information-Path Mediation and Auxiliary-Leaf Obstruction

**Verdict:** No receiver-output-wire-controlled gate release found; stronger scoped obstruction established for this readout architecture. The prior G-033 readout wire is a passive auxiliary leaf of a surviving receiver. Severing it cannot suppress other native principal-pair rewrites or prevent a different gate's principal port from being released. See `genesis_0_34_report.md` for the exact theorem assumptions and proof.

## New files

- `g034_mediation.py` — deterministic two-base one-swap exhaustion, local multi-swap design survey, postdecoded time-local cuts, paired robustness, replay, recomputation.
- `g034_leaf_lemma.py` — seeded random graph generation, lockstep original-law executions, passive-leaf invariant, principal-cut negative control, replay.
- `g034_results.json` — numerical archive and witness histories, including 8,000 random worlds, 8,000 local-swap attempts, 544 exhaustive one-swap attempts, and time-window interventions.
- `test_g034.py` — 29 new regression tests.
- `g034_verify_package.py`, `G034_FILE_MANIFEST.json`, `SOURCE_INTEGRITY_0_33.json` — independently checked source and evidence hashes.
- `genesis_0_34_report.md` — complete scientific analysis.

All 107 inherited Python files remain byte-for-byte intact, including the six-law founding kernel. The initial designs, binary packet preparation, packet attachment and counterfactual cuts are all external laboratory actions; **only `Universe.rewrite` is a native transformation**.

## Reproduce from extracted ZIP

```sh
python -m unittest -q test_g034
python g034_mediation.py verify --report g034_results.json
python g034_verify_package.py
```

To regenerate the experimental JSON (intentionally replaces its archived copy):

```sh
python g034_mediation.py run --attempts 4000 --seed 34034 --report g034_results.json
```

The complete inherited-and-new regression suite should be run in three groups to avoid single-run timeouts:

```sh
python -m unittest -q test_genesis test_explorer test_invariant test_resilience test_recovery test_functional test_contact test_exchange test_bridge test_assimilation test_g011 test_g012 test_g013 test_g014 test_g015 test_g016 test_g017 test_g018 test_g019 test_g020
python -m unittest -q test_g021 test_g022 test_g023 test_g024 test_g025 test_g026
python -m unittest -q test_g027 test_g028 test_g029 test_g030 test_g031 test_g032 test_g033 test_g034
```

## Scientific boundaries

The theorem only concerns an auxiliary wire of an unconsumed surviving receiver under subsequent native rewrite-only continuation; it does not generalize to cutting principal-active wires, consuming/replacing a receiver, external contacts between steps, changing observation semantics, or unrelated computational architectures. The 1,555 randomized worlds in which a connected receiver became eligible for principal interaction were censored **before that interaction**. The scoped theorem is supported by induction on native port rewrites; randomized trials provide corroboration rather than proof by sampling.

No self-sustaining computation, no inherited intelligence and no reusable arbitrary-word protocol is claimed.
