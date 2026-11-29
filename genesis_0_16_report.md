# GENESIS G-016 — Native Port-Token Communication and Reusability

**Date:** 2026-11-22  
**Status:** Executed; positive one-use native signal transport, negative repeated-communication screen.  
**Founding rules:** Original six Lafont interaction-combinator rewrite cases unchanged; no new native law.

## Question and falsifiable criteria

Can input-dependent information travel through actual graph rewrites into a *distinct, fixed receiver port*, such that the receiver obtains a recognizable token rather than an external observer inferring a message from the shape of nearby graph neighborhoods? Can any such channel deliver a second and third distinguishable input without resetting its world?

Success is split into independent milestones: **A)** one-shot native token transduction; **B)** reusable input-dependent receiver-port events. This avoids representing a hand-constructed wire as a self-maintaining organism.

## Experiment A: engineered native communication channel

Construct a graph of four gamma processors. Connect each processor's auxiliary port 1 to the next processor's principal port 0. Connect the final processor's auxiliary port 1 to the auxiliary port 1 of a **stable delta receiver anchor**. The receiver's principal port remains unused so it survives. The source's principal port is initially free. This construction uses native port graph geometry; no physics extension is required. One input is attached at the source as an explicit host-side initial condition, after which **all** computation is governed only by native rewrite laws.

| Input arm | Output port's endpoint symbol after termination | Native rewrites | Causally detectable arrival? |
|---|---|---:|---|
| No input | Gamma, unchanged from initial | 0 | No |
| Gamma | Gamma, unchanged from no-input | 1 | **No**, indistinguishable from absent input at receiver |
| Delta | **Delta** | **4** | Yes, native gamma-delta commutations, input-descendant token |
| Epsilon | **Epsilon** | **4** | Yes, native gamma-epsilon rewrites, input-descendant token |

The delta and epsilon inputs pass through four processor stages and change the receiver port only on rewrite number four. This is literal **port-state delivery**: the delta receiver anchor is still present, but its original port connection now terminates at a *new input-derived delta or epsilon agent*. The intermediate stage outputs arose from native rewrites, not an inserted message-emitter rule.

**Causal controls:** Severing any one of the four original inter-stage/final connections prevents successful delta or epsilon delivery. No-input world performs zero native rewrites. Gamma demonstrates a crucial non-detection counterexample: source computation can occur without sending a recognizable token. Relabeling all original agent IDs under 64 independent seeds, for all three input types, gives **192/192** identical terminal outcomes. Testing chain lengths from 2 through 16 passes the expected `steps = stages` and output-token checks for both delta and epsilon.

**Replay evidence:** Eight separately initialized worlds (gamma, delta, epsilon, no-input, four epsilon-link ablations) archived as 27 hash-linked initialization/rewrite entries in `g016_relay.sqlite`, independently replayable with `g016_archive.py`. The cut or input is documented as a prepared initial state, not an unaccounted rewrite action. A SHA-256-verified copy of the original kernel was used.

**Failure to reuse:** Source gamma is consumed on every input treatment. The same source interface cannot accept a second input without an extra reconstruction or routing operation. No such reconstruction is present; this device is **one-use**. Therefore this experiment does not satisfy the stronger goal of recurrent signal transmission.

## Experiment B: strict repeated port-state signals

The existing G-015 seed-141 graph with four damage choices is used to search for stronger sustained signaling, preserving the G-010 **separate experimental** contact physics. Each world receives gamma/delta/gamma/delta inputs in four rounds. Counterfactual gamma, delta, no-material, and no-contact branches begin at the **same** pre-round state; only the scheduled actual input branch continues the live world.

The receiver now exposes only its existing physical port's linked native symbol and peer port index; the observer does not use the two-hop shell signature or rewrite-rule name to decide which symbol arrived. An output-event is a changed port state caused by a native rewrite. We count all endogenous control events, demand actual input-ancestry participation, differing gamma/delta port-event sequences, difference from *both* raw controls, survival of the fixed anchor, and no direct laboratory contact at the receiver anchor.

| Cohort | Starting states | At least one causal port response | Two consecutive | Three consecutive |
|---|---:|---:|---:|---:|
| Initial calibration, physical seeds 0–127 | 512 | 8 | 0 | 0 |
| Independent range A, seeds 2048–2175 | 512 | 8 | 0 | 0 |
| Independent range B, seeds 4096–4223 | 512 | 6 | 0 | 0 |
| **Total** | **1,536** | **22** | **0** | **0** |

The criterion admits **22 one-round responses** and **no consecutive two-round output-channel responses** in this family. A qualifying seed `(damage=3, physical seed=3)` passes only in round four; transporting physical port marks and receiver anchor across 64 independent relabelings yields **64/64** equivalent observer results. This is a limited screen on variants of one handpicked reference graph, not a proof that all possible Genesis structures lack reusable port signals.

## Scientific interpretation

The six native rewrite rules **permit construction of a short, multi-hop, input-dependent, exact-port transduction pathway**. The epsilon and delta output endpoints are literal mathematical tokens carried by graph edges, not classifications inferred from a broad structural sensor. The circuit is engineered using known rules, so it is a demonstrated computational mechanism, **not a novel discovery of life or independently evolved messaging**.

The next unsatisfied milestone is a repeatedly operating source/receiver channel. The engineered relay consumes its source and the strict family screen shows no consecutive paired responses. Current tests provide no autonomous energy budget, error correction, message buffering, reproduction, self-maintenance, or evolutionary selection. The observer remains a laboratory tool; there is no autonomous inhabitant decoding the signal.

**G-017 proposed question:** can topology-neutral, general-purpose routing cycles or interaction-combinator constructions regenerate a source *port* and clear an output *port* so that multiple messages travel through a continuing world? Require a persistent receiver, exact port-token decoding, controlled no-contact/ablated-link trials, and at least three uninterrupted input deliveries before calling the channel reusable.

## Reproduction

`python -m unittest -q`; `python g016_verify.py verify`; `python g016_archive.py verify`. Primary source and raw evidence: `g016_port.py`, `g016_archive.py`, `g016_calibration.json`, `g016_holdout_a.json`, `g016_holdout_b.json`, `g016_relay.sqlite`, and `g016_relay_witness.json`. Earlier G-015 data and all original Python modules remain present.
