# Genesis G-031 — Decoder-Branch Convergence

**Scientific status:** The full objective is **NOT achieved**. The experiment finds two preconstructed circuits that expose the **same protected successor** after either binary input, but neither provides two distinct, mutable outputs *at the same observed port*. One provides a **two-port binary distinction** while preserving the other port's mutability; however, the distinguishing second port is itself terminal/free and the common gate still opens when that port is severed. That is **parallel decoding and release, not decoded-output-controlled renewal**.

## Run the experiment

From the extracted `genesis_seed_0_31` directory:

```sh
python -m unittest -q test_g031
python g031_convergence.py verify --report g031_results.json
python g031_verify_package.py
```

The verifier recomputes all 6,376 structural/readout cases and both deterministic helper-graph search cohorts, then replays native rewrites and explicitly labeled external ablations. A full inherited test run can be attempted with `python -m unittest -q`; it is longer-running and is **not** a prerequisite for understanding the G-031 outcome.

To regenerate the report from source (overwriting the JSON):

```sh
python g031_convergence.py run --report g031_results.json
```

## Mathematical question

Starting from the same six small G-027 binary decoder witnesses, can a prebuilt latch be opened after both gamma and delta inputs **while preserving the difference between their decoded outputs**? And does severing the actual decoded-output path after computation prevent release? A successful causal decoder-dependent release must pass both criteria. The founding gamma, delta and epsilon symbols and their six rewrites remain unchanged.

## Results and limits

| Experiment | Result |
| --- | ---: |
| Exhaustive structural/readout variations within declared family | 6,376 |
| Distinct mutable outputs at one observed receiver port | 882 |
| Common successor release observations | 4 |
| Underlying common-release designs | 2 |
| Common release + distinct mutable single-port output | **0** |
| Random helper-network attempts (exploration) | 25,000 |
| Independent helper-network attempts (holdout) | 12,000 |
| Common release with qualified binary output in helper attempts | **0** |
| Node-ID relabel comparisons on two common-release designs | 256 / 256 |
| Rewrite scheduler comparisons on those designs | 40 / 40 |

The two common-release circuits are G-027 decoder reference indices 4 and 5 with mixed gamma/delta caps. For index 4, the **first receiver port** is unchanged, connected to the same delta auxiliary port for both inputs; the **second receiver port** is free after gamma but locked to a delta principal after delta. This two-port state is distinguishable at the same surviving receiver. However, neither of those second-port outcomes is a changeable auxiliary-to-auxiliary connection. The first port remains changeable but does not distinguish gamma from delta.

Crucially, **cutting the distinguishing second port before or after its response does not prevent the successor gate from opening** for either input. Cutting packet delivery or either release-cap trigger does prevent release. Thus the output cannot be credited as the gate-release cause. The two-port result is a useful partial capability, **not a single-port universal decoder and not a proven post-decoding signal-controlled handoff**.

The selected G-030 index-2 witness was rechecked with a **time-localized cut**: the output changed on native rewrite 4, the gate opened later, but severing the output after rewrite 4 did not prevent release. The cap wires were still necessary. This rules out the simple assumption that temporal precedence alone establishes causal control.

## Controls and reproducibility

- Identical initial circuit, fixed dock and physical input-packet geometry for gamma and delta. Only the payload's symbol differs.
- No-contact and severed-packet-delivery controls.
- Successor remains the **same pre-existing node** in both branches; no matching numeric ID of a newly generated node is used as proof of material identity.
- Receiver output observed before and after the complete native transformation history; mutable means a connection to another auxiliary port.
- Host-performed cuts are separately recorded as `host_ablation`; they are not falsely counted as native rewrite laws.
- A selected G-030 internal release circuit and the new two-port common-release circuit are both archived as full states and independently replayed.
- The deterministic structured random generator is **not** a uniform sample over all interaction-net graphs and the zero counts are **not** mathematical impossibility theorems.

## What remains

G-032 should investigate a **true post-decoding control junction**: two different output tokens must reach a common native release interaction without destroying the receiver's independent ability to distinguish them. Test both second-message branches only once release is shown to depend causally on that junction. Do not relax the distinction between native rewrites, external contact, and external ablations.

### Reproduce the entire automated suite in groups

```sh
python -m unittest -q test_genesis test_explorer test_invariant test_resilience test_recovery test_functional test_contact test_exchange test_bridge test_assimilation test_g011 test_g012 test_g013 test_g014 test_g015 test_g016 test_g017 test_g018 test_g019 test_g020
python -m unittest -q test_g021 test_g022 test_g023 test_g024 test_g025 test_g026
python -m unittest -q test_g027 test_g028 test_g029 test_g030 test_g031
```

These three groups contain 330, 143, and 122 tests respectively (595 total).
