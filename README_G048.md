# Genesis Seed 0.48 — G-048: Endogenous Carrier Production and Delivery

**Result:** Finite native carrier birth and delivery in a fully initialized, closed interaction-combinator net; a single initial active pair can initiate a 64-receiver causal D relay. **No after-initialization host packet manufacture, contact, gate search, routing or wire edit.** The binary information and relay hardware are chosen during host construction of the finite seed. No independent open-ended communication or intelligence is demonstrated.

## Quick reproduction (Python standard library)

```bash
python -m unittest -q test_g048
python g048_verify_package.py
python g048_verify_package.py --full
python g048_endogenous.py --save
```

The full verifier checks all release SHA-256 hashes, the unmodified inherited G-047 release, the 120 pinned founding Python modules, every archived native rewrite, 256 eight-symbol parallel histories, 256 histories with a conditional relay, and the 64-receiver serial controls. It rejects altered event histories; the archived witnesses contain **253 independently replayed native rewrite events** (105 parallel and 148 serial).

The five disjoint inherited-plus-new regression groups passed **1,252/1,252 tests**, including **77 new G-048 tests**. Run `python run_g048_regressions.py` to repeat them. Commands and observed outcomes are included in `g048_regression_groups.json` and can be reproduced using standard `python -m unittest -q ...` invocations. Some older suites print ResourceWarnings about SQLite file handles even when tests pass.

## Highlights

- Native gamma–delta commutation **creates** both gamma and delta carrier agents with principal endpoints that can trigger the receiver.
- The initial `G` and `D` worlds have identical anchored register readouts; the choice is stored in the source-side initial wiring. Two native interactions later the register observations distinguish the bits.
- All **256** eight-symbol pre-encoded words decode correctly; every rewrite follows the original six rules. These are independent prepared modules, not a sequential multi-bit protocol.
- Adding a predeclared downstream circuit yields an additional native reaction on D but not G. G is an idle downstream outcome, not an independently transmitted second-hop gamma carrier.
- The **serial variant** begins with exactly one active pair, activates 64 dormant recipients through 128 native rewrites for D, and stops after 2 rewrites for G.
- No result is treated as spontaneous new information, perpetual renewal, a fixed-dock service, autonomous life, or a native gate-selection service.

## New files

- `g048_endogenous.py` — finite initial-net construction, closed native execution, conditional forwarding, serial relay, complete eight-bit enumeration, and counterfactuals.
- `g048_endogenous_results.json` — complete survey, multi-stage witnesses with native rule traces, long-run and negative controls.
- `g048_verify_package.py` — independent native-only event replay, hash verification, optional full regeneration.
- `test_g048.py` — direct source-level G-048 tests and tamper rejection.
- `g048_binary_truth_table.csv` — all 256 eight-bit words, native counts and readout values.
- `g048_serial_trace.csv` — stage-by-stage 64-D chain native rewrites and hashes.
- `g048_architecture_comparison.csv` — explicit G-045/G-047/G-048 host-action boundaries.
- `genesis_0_48_report.md` — full construction, scientific boundaries and falsifiable G-049 objective.
- `G048_FILE_MANIFEST.json` — release file SHA-256 hashes, excluding itself.

## Exact boundary

All agents and contact edges are explicitly host-created **before** the first rewrite. The kernel scheduler remains host-operated, but the transition phase does not contain a host `new_agent`, `connect`, packet preparation, or address resolution call. New agents arise only inside `Universe.rewrite`. Finite resource budgets and a predetermined seed prevent claiming spontaneous indefinite life or continuously generated novel information.
