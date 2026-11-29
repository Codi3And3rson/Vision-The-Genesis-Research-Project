# Genesis G-024 — Native Input Renewal at a Fixed Spatial Dock

**Status:** completed, verified intermediate construction. **Native gate exposure demonstrated; universal mixed-message decoding and self-regenerating communication not demonstrated.**

**Foundation:** Genesis Seed 0.23. All **76** inherited Python files, including the original interaction-combinator kernel and its **six rewrite rules**, remain byte-for-byte unchanged. New code is isolated in `g024_renewal.py`, `g024_verify.py`, and `test_g024.py`.

## Research question

Can an evolving interaction-combinator graph expose its next receiving gate *using only native transformations*, so an environmental input packet always enters at the same spatial location **without** a controller reading the receiver's topology or choosing the next stage's node ID?

G-023 needed a host graph traversal after every message to locate a different available gate. G-024 removes that routing requirement for a fixed, preencoded sequence by adding a **prebuilt release pair** to every future gate.

## Construction

The existing G-022/G-023 ladder has one free principal port per gate at the start. In G-024, all gate agents occupy a fixed **dock cell (0, 0)**, but only the first gate principal starts free. Every later gate principal is attached to the auxiliary port of a gamma **protective cap** agent. Each cap has a partner gamma whose principal is not initially connected to it. Both principals are wired to previously unused auxiliary ports of the preceding computational stage.

A matching loop-bearing gamma or delta packet is inserted at the dock and a **generic contact policy** connects it to the **unique free principal at that cell**. This policy does not check symbols, stage numbers, or receiver connections.

Three consecutive lawful rewrites result (except at the final stage):

1. **Packet + current gate:** matching-symbol annihilation, connecting the two stage principals.
2. **Current stage pair:** matching-symbol annihilation, changing the *same surviving receiver's* auxiliary connection and joining the next cap pair's two principals.
3. **Next cap pair:** gamma–gamma annihilation. One auxiliary arm ends at the future gate principal and the other is free, so that future principal becomes free at the dock.

After the third rewrite, **exactly one dock principal is free**. The next packet can arrive at the *same physical cell*, with no gate lookup. No extra rewrite law, special-purpose `repair()` routine, graph-following selector, or source-stage index is consulted by the run-time contact controller.

This is a **fixed spatial inlet, not a fixed surviving agent or node port**. Each consumed gate is replaced by a *different pre-existing gate* now exposed at the same coordinate. The environment still provides a packet and determines its timing and gamma/delta type; those external actions are explicitly marked in the event history.

## Outcomes

| Measurement | Verified result |
|---|---:|
| Constructed circuit variants | **24/24** completed every matching packet round |
| Stage lengths | **7, 8, 12, 32, 64, 96** |
| Gate sequences | Uniform gamma, uniform delta, and two alternating variants |
| Longest completed input sequence | **96 packets** |
| Native rewrites for 96 stages | **287** (`3N − 1`) |
| Stable receiver | Survived and remained auxiliary-mutable in all 24 variants |
| Unique exposed dock gate | Yes, at every preterminal quiescent checkpoint |
| Node-ID relabel trials | **256/256** |
| Scheduler trials | **48/48** (minimum, maximum, sampled random) |
| Exhaustive seven-symbol binary trials | **512** (128 words × 4 prebuilt gate patterns) |
| All-seven successes on arbitrary input words | **4/512**, exactly the four preencoded matching words |
| Archived worlds | **4**, all independently replayable |
| G-024 targeted tests | **29** |
| Full inherited-and-new suite | **438/438** |

At the final stage, the circuit has consumed its last protected gate; the receiver remains connected through a mutable auxiliary port, but there is **no next exposed dock input**. The construction is therefore *finite*, not self-sustaining.

### Counterfactual / ablation results

The first stage is interrupted at three different protection-pair connections:

- **Disconnect either cap's principal activation wire:** the current output can still change, but the cap pair never becomes active and the next gate stays blocked. The unique dock inlet vanishes after one message.
- **Disconnect the cap from the future gate:** the next gate is prematurely exposed. Two gates become available at the dock, so the type-agnostic unique-contact policy refuses the input rather than selecting one arbitrarily.
- **Wrong-symbol packet:** the environment still contacts the single exposed gate (no favorable symbol selection). Unlike-symbol commutation drives the receiver into an absorbing or lost state under this test; the preencoded circuit cannot accept the rest of the input word.
- **No-input control:** the initial network is quiescent and emits no receiver changes on its own.

The original kernel's `Universe.rewrite()` consumes *both* agents in every active principal-to-principal pair. Consequently, the **same principal port on the same persistent agent cannot serve as the input for two such rewrites**. G-024 avoids that constraint by having a fixed *location* containing a succession of different gate agents. This argument is scoped to principal-principal input and does not exclude other abstract interfaces.

### Critical limits

1. **Message language preencoded.** The type of each new gate is determined at construction. This is not a general decoder or an arbitrary mixed gamma/delta channel. Exactly 4/512 trials meet the strict seven-round criterion across the chosen patterns.
2. **Finite, preconstructed material.** Two cap agents are added per protected future gate. Each successful round consumes a gate, an external packet, two stage agents, and usually a cap pair. No construction or regeneration of new stages occurs.
3. **Environmental spatial hypothesis.** Every gate is initially assigned to the same conceptual dock cell. All other agents are outside. This is a separate **contact/geometry model**, not one of the six native laws. It is an intentionally idealized mathematical contact environment, not a claim of physical feasibility.
4. **External packet preparation and delivery.** The host still creates loop-bearing packets, supplies them at the dock, and schedules rounds. What became *native* is exposure of the next principal port, **not** the origin of messages.
5. **External readout.** An observer detects changing native symbols at one surviving receiver auxiliary port. The net has not been shown to understand messages or preserve itself indefinitely.
6. **No evolution or spontaneous discovery.** The protective cap architecture was explicitly designed and constructed for the test. It is mathematical engineering using valid laws, not evidence of emergent life or autonomous intelligence.

## Replay and integrity

`g024_archive.json` stores four complete initial/final states, all external dock packet additions, every native rewrite, updated physical positions, and a hash-linked event ledger. `g024_verify.py` independently replays those histories **without calling `g024_renewal.run()` or its input selector**. The verifier recomputes the numerical experiment, checks the baseline source hashes, and validates every packaged file checksum.

Reproduce on Python 3.10+ (standard library only):

```sh
python -m unittest discover -q
python g024_renewal.py experiment
python g024_renewal.py archive
python g024_verify.py --full --manifest
```

The kernel SHA-256 is `67ae1afcbac32ca8d6422c95c331dfda5bba367cda8d6d4cfd2b85b9cec1ace2`.

## Scientific judgment and next experiment

**G-024 demonstrates that a native annihilation cascade can uncap successive principals and thereby maintain a fixed *spatial* input location for a finite, preencoded symbol sequence.** It eliminates the G-023 host graph-traversal step. It does **not** meet the stronger universal binary message objective because mismatched inputs still saturate the receiving structure.

**G-025 — Input-Type-Independent Dock:** The next experiment should test a circuit whose dock offers a lawful route for **either gamma or delta at each round**, with actual receiver outputs distinguishable between them. The host must still see only the generic dock cell, never select a gate by symbol; controls must cover all 128 seven-symbol words and ensure the receiver remains usable after every word. A genuine success must avoid treating externally supplied gate selection as native decoding.
