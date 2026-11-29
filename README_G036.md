# Genesis Seed 0.36 — G-036 Active Information-Controlled Branch Selection

**Outcome:** A constructive **one-use, bit-selective, two-successor routing primitive** using only the original six Genesis interaction-combinator rewrite rules. A gamma first input exposes prebuilt `primary`; a delta first input exposes prebuilt `alternate`. The other target is respectively protected or consumed. Distinct receiver observations and receiver auxiliary-port mutability survive both reactions. **No reusable two-message decoder has been demonstrated.**

## Reproduce (Python standard library only)

From the extracted ZIP directory:

```sh
python -m unittest -q test_g036
python g036_selector.py verify --report g036_results.json
python g036_selector.py verify --report g036_results.json --full
python g036_verify_package.py --full
```

The `--full` verifier regenerates the entire numerical report and checks it against `g036_results.json`. The per-event verifier reconstructs the externally attached first input, reapplies every archived `Universe.rewrite`, and replays the recorded post-decoding host interventions. It also reconstructs all four second packet contacts, and replays those native continuations.

Inherited regression groups:

```sh
python -m unittest -q test_genesis test_explorer test_invariant test_resilience test_recovery test_functional test_contact test_exchange test_bridge test_assimilation test_g011 test_g012 test_g013 test_g014 test_g015 test_g016 test_g017 test_g018 test_g019 test_g020
python -m unittest -q test_g021 test_g022 test_g023 test_g024 test_g025 test_g026
python -m unittest -q test_g027 test_g028 test_g029 test_g030 test_g031 test_g032 test_g033 test_g034 test_g035 test_g036
```

## Circuit construction

The baseline is the dormant G-033 16-agent mutable binary decoder (not the less effective two-port reference). It has a `primary` gamma successor, node 16, initially principal-locked. **Before any input**, the experimenter adds exactly two ordinary agents (not new physics): a gamma `selector` (initial node 17), and a delta `alternate` successor (initial node 18). Using original agent ports, the experimenter connects:

- `selector.principal` to initial `cap_b.aux1` (initial agent 15)
- `selector.aux1` to `alternate.principal`

Both successor principals are occupied before input. No native principal–principal rewrite is initially available. The prebuilt gamma `head`, `primary`, and `alternate` share the same *idealized spatial dock* coordinate. Only the head can receive the first packet; after its consumption exactly one successor becomes free at the dock.

The first gamma/delta symbol is prepared on the existing packet payload by a **host action**; host contact joins the pre-existing packet carrier principal to the head principal. Only then do native rewrites commence. This is not autonomous input emergence or physical socket hardware.

## Native branch reactions

| First packet symbol | Primary (gamma) | Alternate (delta) | Receiver port-2 observation | Rewrites after first contact |
| --- | --- | --- | --- | ---: |
| gamma | free | protected | delta, auxiliary port 2 | 5 |
| delta | consumed | free | delta, auxiliary port 1 | 6 |

The delta route's active delta–delta annihilation joins the original cap-b auxiliary port (bearing the selector's gamma principal) to the principal of the primary gamma gate. That creates a subsequent gamma–gamma annihilation; its crossed auxiliary connections free the alternate delta gate. On the gamma route, cap-b survives and the selector remains protected; the original primary becomes free. **The gates were preconstructed, not produced by the received bit.**

The observed receiver is a passive auxiliary boundary. The two outcomes differ by which auxiliary port of a delta agent the receiver connects to. Neither receiver observation directly drives the selector; the *rewrite-active internal path* produces the choice.

## Causal interventions at post-decoding checkpoint

For each first bit, the experiment takes the earliest checkpoint where receiver port 2 first changes while both successors remain protected. Every post-checkpoint intervention listed below is **host applied**; all following reactions remain native.

| Intervention | Gamma outcome | Delta outcome | Interpretation |
| --- | --- | --- | --- |
| none | primary free | alternate free | native branch selection |
| cut active-carrier principal pair | no free successor | no free successor | active rewrite needed |
| cut passive receiver observed edge | primary free | alternate free | readout wire not causal |
| cut selector bridge from original cap-b | primary free | primary free | removes delta-specific routing; first wire cut does not itself unlock either gate |
| swap active-carrier auxiliary connections | no free successor | primary free | active topology determines gate choice |
| flip active-carrier agent symbol | nonbaseline state | nonbaseline state | mutation changes pathway; not claimed as reversible decoding |

**Strongest intervention:** swapping the carrier's two auxiliary connections after *delta* decoding redirects the newly available gate from alternate to primary while preserving the observed output. This establishes a causal role for active internal topology in the branch choice, *not* for the passive observed receiver wire.

## Bounded circuit survey and invariance checks

The exhaustive, declared local design family attaches a two-agent selector to one initially free auxiliary port of the 16-agent baseline; it varies selector type, outgoing auxiliary port, and alternate type. Of 72 variants, **6** meet the paired branch-selective criteria, including the selected circuit. Six are labeled designs; they are **not** claimed to be six unrelated mathematical isomorphism classes.

The selected circuit passes **98 paired conditions** (64 seeded node-ID relabelings, min/max scheduler and 32 randomized schedulers), or 196 gamma/delta world executions. This is a finite invariance assay, not a proof for arbitrary unbounded rewrite strategies.

## Second-message truth table: negative result

After the first world becomes quiescent, a host prepares and attaches a self-looped single-agent packet at the **only** available gate at the idealized dock (without choosing a gate by node index). All four words GG, GD, DG, DD trigger at least one native rewrite. However **0/4** produce a second change to the receiver port-2 observation. Therefore **binary renewal remains unsolved**; this experiment demonstrates routing/selective authorization, not a complete information channel.

## Scientific limits

This work does **not** establish life, intelligence, self-repair, self-maintenance, autonomous resource access, creation of new gates, or indefinite operation. Graph construction, packet symbol preparation, input contact, counterfactual cutting and swapping are external laboratory operations, explicitly separated from the kernel's six native rewrite rules. The source of the kernel is immutable in this package.

## File map

- `g036_selector.py`: experiment, exhaustive 72-design survey, causal interventions, 98-condition robustness, second-message assay, native event replay and complete recomputation.
- `test_g036.py`: 35 focused regression tests.
- `g036_results.json`: exact constructed graph, two first-input histories, 12 post-decoding intervention histories, four second-message histories, survey and robustness results.
- `genesis_0_36_report.md`: scientific report and limitations.
- `SOURCE_INTEGRITY_0_35.json`: byte-level SHA-256 of every inherited Python module.
- `G036_FILE_MANIFEST.json`: release-file checksum manifest, excluding itself.
- `g036_verify_package.py`: independent package source and numerical verification.

**Next research question (G-037):** can the newly selected successor gate be connected to a native decoder stage so that the *second* packet changes the surviving receiver in all four binary words, without external gate selection, reset, or reconstructing the graph?
