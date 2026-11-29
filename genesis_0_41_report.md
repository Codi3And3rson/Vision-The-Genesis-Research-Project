# Genesis Seed 0.41 — G-041: Native Gate Banking and the Fixed-Dock Obstruction

## Abstract

**Positive, explicitly conditional result.** The unchanged Genesis six-rule `genesis_kernel.Universe.rewrite` can create future input gates *natively* from a constant five-agent initial net. With the same host-manufactured three-agent input packet geometry as G-040, a deterministic **external** routing rule selects the lowest-ID available native-born delta agent in the connected component of a surviving root. A sequence of 100 gamma inputs was accepted, one after the other, with no additional prebuilt gate or output lane; the first gate is prebuilt and every subsequent contacted gate was created in a prior native rewrite. Every contact caused genuine native activity; all stages ended quiescent. The 100-message run used 301 native rewrites and finished with 499 live agents and a bank of 101 available delta gates. A separately saved 40-message native-event trace contains 121 individually replayable kernel rewrites.

**Negative/full-objective boundary.** This is **not** a reusable fixed physical input port, a bounded-state perpetual circuit, an autonomous native router, or a binary-universal channel. A human/host continues to manufacture every input packet and identify and attach it to a new free gate by examining the graph. Delta inputs spend stored gates; long delta runs stall. The root port retains at most the *first* message's symbol, not a validated append-only bit history. The net's live-agent and memory usage grows with accepted gamma inputs.

Two complete **restricted-family** screens (21,272 anchored-pointer motifs and 3,108 packet shapes with four host-selection policies each) also failed to locate a stronger two-way renewable interface. These are not an impossibility result for interaction combinators generally.

## Source and experimental contract

- Exactly the original `gamma`, `delta`, `epsilon` interaction-combinator rules; the founding kernel SHA-256 is `67ae1afcbac32ca8d6422c95c331dfda5bba367cda8d6d4cfd2b85b9cec1ace2`.
- A five-agent host-prepared seed contains the sole prebuilt gamma input gate, a delta clock, delta anchor, delta root receiver, and gamma stopper. Four wires connect the gate and anchor to that root and stopper. No future input gate or output register is installed.
- Each later input is the **same fixed-geometry G-040 packet**: one variable gamma/delta message agent, one fixed gamma helper, and one fixed delta helper. Message auxiliary 1 joins delta helper principal; message auxiliary 2 joins gamma helper principal. These three agents and their two packet wires are explicitly constructed **by the host** each time.
- First input contacts the seed's prebuilt gamma principal. Subsequently, the host searches the receiver-connected graph for available **delta agents allocated by a previous native rewrite**, and attaches the next message principal to the lowest-ID member's principal. The routing rule is deterministic, but it is an **external inspection and contact**, not an interaction-combinator instruction. The contact ID is allowed to depend on earlier native state; there is no fixed physical contact port across different histories.
- The agent graph evolves *only* through `Universe.rewrite` after external contact. No host function rewires or changes the symbol of any internal agent after initial construction. Native allocation is distinguished by noting the `next_id` immediately after host packet manufacture; only IDs allocated thereafter during `rewrite` qualify as native-born.
- Each stage drains all native active pairs until quiescence. No new host packets are created during native draining.

## An exact fixed-physical-dock obstruction

**Proposition.** For the interface protocol in which a host attaches a new agent's principal directly to a particular surviving gate's principal, that *same physical gate agent* cannot be reused for a second native-contact computation once the first contact has resolved to a quiescent state without further host disconnection.

**Proof.** Immediately after principal–principal contact, the gate and message form an active pair. While their principal endpoints are connected to each other, neither agent can participate in an active pair with any other agent. A native rewrite at some other pair cannot detach this principal–principal edge because native rules modify only consumed-pair incident wires. Thus the active pair persists until it is itself rewritten (or until non-native intervention). Every one of the six native rules consumes both participants. Therefore, any quiescent state achieved after resolving the contact has consumed the original physical gate. A later native operation cannot use that same agent principal again. QED.

This theorem constrains **same-ID principal-contact reuse**, not logical replacement by a native-born agent, external routing to another port, or an entirely different interface convention. G-041 explicitly tests logical native-born replacement, while acknowledging that choosing the next agent is host-side.

A second resource bound is immediate from the unchanged operational kernel: each native rewrite decrements `fuel` by one, so a finite unreplenished fuel budget cannot sustain infinitely many computationally causal contacts. With fixed finite capacity, the number of **physical graph configurations up to relabeling** is also finite. No fixed-capacity graph can retain an injective terminal encoding for all binary words of unbounded length. This statement excludes the kernel's unbounded bookkeeping identifiers and any external archives; those are not an intrinsic finite graph memory.

## Constructive native delta-gate bank

The experiment uses a root-connected **bank**, not a preconstructed chain. A gamma input can create additional free delta principals through native gamma–delta commutation, and a delta input contacting a banked delta gate consumes a gate via delta–delta annihilation. This produces a conditional graph-rewriting resource account. All host-injected packet agents are excluded from the native-born gate inventory; only native-created agents with free principals, still attached to the root's connected component, qualify.

**Observed pool behavior for completed histories in the enumerated domain:** first gamma input leaves **2** available native-born delta gates; first delta leaves **1**. At each later accepted stage, gamma increases the pool by **1** and delta reduces it by **1**. The implementation verifies this rule after every stage; it is an experimentally checked relation on this construction, *not* a proved theorem for arbitrary interaction nets or arbitrary scheduling.

| Word | Gates after each accepted message | Complete? | Gate available afterward? |
|---|---|---|---|
| GG | 2, 3 | Yes | Yes |
| GD | 2, 1 | Yes | Yes |
| DG | 1, 2 | Yes | Yes |
| DD | 1, 0 | Yes | **No** |
| GDD | 2, 1, 0 | Yes | **No** |
| DDG | 1, 0 | **No**, third contact impossible | No |
| GDDD | 2, 1, 0 | **No**, fourth contact impossible | No |

The bank is **not** a self-driving input queue. The host examines the currently present nodes and chooses a new target; if the bank is empty, the trial stops rather than inventing a new gate or force-rewiring a consumed one.

### Complete bounded binary history enumeration

Every binary word of each length was run independently from the *same five-agent seed*. “Completed” means all requested inputs had genuine native contacts; it does **not** mean another free gate remains after the final input.

| Requested messages | Histories attempted | Histories completed | Completed histories with further gate | Distinct readouts at fixed root port |
|---:|---:|---:|---:|---:|
| 1 | 2 | 2 | 2 | 2 |
| 2 | 4 | 4 | 3 | 2 |
| 3 | 8 | 6 | 5 | 2 |
| 4 | 16 | 10 | 9 | 2 |
| 5 | 32 | 18 | 16 | 2 |
| 6 | 64 | 32 | 30 | 2 |
| 7 | 128 | 60 | 55 | 2 |
| 8 | 256 | **110** | **105** | **2** |

**Interpretation:** the fixed root's auxiliary-1 readout becomes linked to a principal token after the first bit, then remains unchanged by subsequent native computation. Other parts of the graph and the gate inventory can depend on later input history, but the experiment does **not** establish that all accepted binary words are reconstructable from a native terminal observation. This is a *gate-availability* experiment, not a replacement for G-040's 512/512 distinct nine-bit truth table.

### Long same-symbol witness and resource accounting

| Metric | 40 gamma inputs | 100 gamma inputs |
|---|---:|---:|
| Prebuilt seed agents | 5 | 5 |
| Host-manufactured input packet agents (cumulative) | 120 | 300 |
| Host-prebuilt *future* input gates | 0 | 0 |
| Native rewrites | **121** | **301** |
| Quiescent terminal live agents | 199 | **499** |
| Native-born available delta gates | 41 | **101** |
| Root readout | Gamma principal | Gamma principal |
| Next input gate present | Yes | Yes |

For the **tested all-gamma stream**, the recorded counts follow `3n+1` rewrites, `5n−1` live agents, and `n+1` available delta gates. These formulas summarize the observed construction; continuation for every `n` is not proved and real runs remain capacity/fuel bounded. Packet manufacture itself does not constitute native construction. The 100-gamma test relies on `capacity=4096`, `fuel=4096`, and significant growth in live net size, unlike a constant-size recycling machine.

A 28-condition scheduler screen (two 12-message prefixes × min/max/12 seeded random schedulers) completed without violating quiescence, pool accounting, receiver preservation, or native gate provenance. This is a bounded robustness check, not a proof of scheduler independence.

## Restricted-family negative experiments

**Screen A: rooted pointer motifs.** The root is a surviving delta agent; a gamma gate's auxiliary-1 is prewired to a gamma/delta bridge principal, and that bridge's auxiliary-1 to root auxiliary-1. Remaining ports, plus 0–2 gamma/delta helpers, range over **all labeled partial matchings**. All G-040 external packet contacts are identical for both input bits.

- Shapes enumerated: **21,272**.
- Initially active helper pairs excluded: **1,856**.
- Both input branches quiescent and root surviving: **19,416**.
- Cases where the root auxiliary-1 points to a native-born agent's auxiliary port and that agent has a free principal, in **both** branches: **0**.
- Even the weaker test (an old *or* new eligible delta/gamma auxiliary endpoint) produced **0** for this exact scaffold.

**Screen B: host-routed birth-chain alternatives.** Hold the five-agent seed fixed, vary all 1- or 2-helper gamma/delta packet partial matchings and try four predeclared routing options (gamma or delta native-born gate, minimum or maximum ID in the root-connected component). A success requires each bit at every stage to create a further root-connected, free, native-born gate of the selected type.

- Packet shapes enumerated: **3,108**; prematurely active shapes excluded: **304**.
- Four-selection-policy evaluations of dormant candidates: **11,216**.
- Evaluations maintaining a new gate after **both first-input branches**: **128**.
- Evaluations maintaining a new gate after **all four two-input branches**: **0**.

Both screens are **complete only for their specified topology, input alphabet, packet family, scheduling, and selection rules**. They cannot disprove more complex native renewable interfaces or universal interaction-combinator computation.

## Causal controls and integrity

- **No-contact sham:** after two gamma inputs, manufacture the exact next packet without contacting any gate. No native active pair or native rewrite appears; the available gate remains untouched. The global state changes merely from host packet manufacture, which is separately recorded and never misreported as native action.
- **Event replay:** a saved 40-gamma trajectory includes every contacted state, every native pair and rule, every post-rewrite digest, and every complete post-stage state. The independent verifier recreates each host contact, replays all **121** native rewrites using the original kernel and checks exact state equality and the gate-pool provenance at every step.
- **Inheritance:** the complete prior G-040 file manifest (395 hashed files), the 120 source-integrity-pinned inherited Python modules, and the founding kernel hash are verified without alteration.
- **Recomputation:** `g041_verify_package.py --full` independently recomputes both bounded design surveys, all 510 one-to-eight-input histories (the total across lengths), 28 scheduler cases and the full 40-stage native trace. The standard mode also reruns the 100-input witness.

## Reproduce

Requires the Python standard library only, from the extracted release directory:

```bash
python -m unittest -q test_g041
python g041_gate_bank.py
python g041_research.py --helpers 2
python g041_renewal.py --helpers 2 --depth 3
python g041_verify_package.py
python g041_verify_package.py --full
python g040_verify_package.py
```

The software is a mathematical interaction-net experiment, not a biological model. Neither life, intelligence, autonomy, inherited agency, nor an indefinitely self-sustaining conversational interface has been shown.

## Next falsifiable hypothesis — G-042

**Can a natively generated next gate become discoverable through a fixed surviving interface without the host searching the graph?** Build a persistent, externally addressable **logical dock** with a topology-defined pointer to the next native-born gate. Require gamma and delta input branches, at least four successive native contacts, preservation of distinguishable per-message information *within the net*, and a capacity/fuel/agent-growth ledger. Contact is allowed only through a predeclared interface rule that does not inspect arbitrary hidden nodes or select a gate based on the input bit. A failure should report whether the obstruction arises from principal locking, insufficient native generation, pointer loss, nondeterministic scheduling, or finite resources.
