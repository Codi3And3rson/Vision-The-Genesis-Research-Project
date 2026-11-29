# G-032 — Post-Decoding Signal Junction

**Status:** Narrow post-output-change release junction demonstrated; **decoded-output-controlled renewal not demonstrated**.

All original gamma/delta/epsilon interaction-combinator rewrite laws remain unchanged. The test environment supplies packets and performs designated ablations; these actions are NOT native physics.

## Source and evidence

- `g032_junction.py` — reproducible paired-arms experiment, local graft search, relabeling/scheduler checks, event replay, and numerical verifier.
- `g032_results.json` — two time-localized witness families, 16 hash-linked world histories, robustness results and two independent 2,400-attempt one-swap cohorts.
- `test_g032.py` — 23 new regression tests.
- `genesis_0_32_report.md` — experiment interpretation, controls, null results, scope.
- `g032_manifest.json` and `g032_verify_package.py` — package integrity and independent evidence verification.

## Reproduce

In the extracted directory:

```sh
python -m unittest -q test_g032
python g032_junction.py verify --report g032_results.json
python g032_verify_package.py
```

To regenerate the complete G-032 evidence from the founding source (overwrites `g032_results.json`):

```sh
python g032_junction.py run --attempts 2400 --seed 32032 --report g032_results.json
```

The `run` invocation produces two cohorts: seed 32032 and a holdout at seed 32033. The independent `verify` invocation completely recomputes them and replays all 16 histories. Both require no network access.

## Full inherited regression suite

Run these groups separately if a single invocation exceeds execution limits:

```sh
python -m unittest -q test_genesis test_explorer test_invariant test_resilience test_recovery test_functional test_contact test_exchange test_bridge test_assimilation test_g011 test_g012 test_g013 test_g014 test_g015 test_g016 test_g017 test_g018 test_g019 test_g020
python -m unittest -q test_g021 test_g022 test_g023 test_g024 test_g025 test_g026
python -m unittest -q test_g027 test_g028 test_g029 test_g030 test_g031 test_g032
```

Each reported result should list the passes by group; interrupted runs are never counted as passed.

## Interpretation guardrails

- The first readout change occurs on native step 3 under the baseline scheduler; the common successor opens on step 6 for gamma and step 5 for delta.
- Cutting the later active pair of the original `cap_b` prevents release under both inputs; cutting the *observed output wire* at the same causal window does not.
- **Temporal sequence is not causal mediation by decoded output.** A junction necessary for release is not necessarily a pathway controlled by information at the receiver.
- Successor identity is tracked by an original agent role; it is not inferred from a numerical ID generated in a rewrite.
- No external repair/reconstruction of the circuit occurs in experimental treatment arms, but packet attachment and causal cuts are external test actions.
- All 4,800 local-wiring attempts belong to a bounded, nonuniform search family; zero complete decoders does not prove no such circuit exists.
