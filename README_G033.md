# G-033 — Two-Path Signal Factoring

**Research verdict:** a common necessary latch and a distinct-mutable-output/common-release graph were found. **Decoded-output-controlled gate renewal was not established.** This is a finite, falsifiable experiment with a preserved negative result.

All six founding interaction-combinator rules are inherited unchanged. Any preparation, external packet contact, initial design rewiring, or counterfactual cut is host-side experimentation, not native computation.

## Files

- `g033_factoring.py` — initial-state preparation, native checkpointed rewrites, exhaustive per-checkpoint single-wire cuts, two-swap design survey, node-ID and scheduling robustness, event replay, and recomputation.
- `g033_results.json` — full causal cut maps for both input symbols, two deterministic 8,000-attempt cohorts, two hits representing one unique graph, and 74 paired robustness checks.
- `test_g033.py` — 18 new regression tests.
- `genesis_0_33_report.md` — scientific results, controls, limitations, next hypothesis.
- `g033_manifest.json` and `g033_verify_package.py` — SHA-256 package checks and independent experiment verification.

## Reproduce

In the extracted directory, execute:

```sh
python -m unittest -q test_g033
python g033_factoring.py verify --report g033_results.json
python g033_verify_package.py
```

To regenerate source evidence (overwrites `g033_results.json`):

```sh
python g033_factoring.py run --seed 33033 --attempts 8000 --report g033_results.json
```

The two search seeds are `33033` and `33034`. Recomputing the results requires no internet access and uses the Python standard library.

The complete inherited and new test suite is divided to avoid execution timeouts:

```sh
python -m unittest -q test_genesis test_explorer test_invariant test_resilience test_recovery test_functional test_contact test_exchange test_bridge test_assimilation test_g011 test_g012 test_g013 test_g014 test_g015 test_g016 test_g017 test_g018 test_g019 test_g020
python -m unittest -q test_g021 test_g022 test_g023 test_g024 test_g025 test_g026
python -m unittest -q test_g027 test_g028 test_g029 test_g030 test_g031 test_g032 test_g033
```

## Scientific guardrails

The two search hits are *duplicate initial graph states*. The single candidate's output difference is the port number on a delta peer, not a difference in peer symbol type. The host ablation of the observed output does not block release. Native cut-set intersection does not by itself demonstrate information flow, even if the junction appears after the observed output change. Do not claim all four two-message sequences, self-sustaining computation, or mathematical life.
