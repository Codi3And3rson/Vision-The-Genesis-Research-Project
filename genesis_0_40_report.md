# Genesis Seed 0.40 — G-040: A Finite, Natively Armed Message Cascade

## Abstract

**Constructive positive result.** Under the unmodified `genesis_kernel.Universe.rewrite` interaction-combinator laws, there is a prebuilt circuit with a **single fixed physical second-message contact** that native computation releases after either first input. Its **third-message gate stays protected after every first-input history and immediately after the external second contact**, becoming free **only through native rewrites triggered by the second message**, for all four possible two-message histories. Each message changes one dedicated receiver observation without erasing earlier observations. The scheme extends by finite, repeating prebuilt gate-clock units: all 512 length-nine binary histories yield distinct nine-lane terminal observations after native changes at every stage. All 1,016 distinct input histories of length three through nine were exhaustively tested with the same stage geometry family (8+16+32+64+128+256+512).

**Explicit boundary:** The host still constructs the full initial circuit and every later input packet, assigns the first payload symbol, and physically attaches each packet to its predeclared gate. No host operation reconnects internal circuitry after construction. The finite prebuilt cascade is **not** a self-expanding, self-rearming, or autonomous channel; it avoids locked earlier lanes by creating new ones. The original G-037 selected two-gate idealized shared dock is no longer used for message two.

## Constructive gate and clock geometry

Start from the fully unmodified G-039 prebuilt world (including the dormant G-037 relay skeleton). The original receiver `R=1` is delta. The G-039 gamma bridge `T=19` is connected:

| Prebuilt connection | Purpose |
|---|---|
| `T.principal — head(12).aux1` | Initially protects physical input gate for stage 2; native first-message computation consumes head and releases T |
| `T.aux1 — anchor(4).principal` | Makes second input write `R.aux1` through native interactions |
| `T.aux2 — Q3.principal` | Carries second-stage computation into a downstream delta clock Q3 |
| `Q3.aux2 — V.principal` | Protects the third input gate V even after the first message |
| `V.aux1 — A3.principal` | Makes the third input write a newly prebuilt delta receiver `R3.aux1` via a delta anchor A3 |
| `A3.aux1 — R3.aux1` and `A3.aux2 — gamma stopper.principal` | Completes the next output lane without activity before contact |

The downstream clock `Q3` is **delta**, the downstream gate `V` is **gamma**, the output anchor and receiver are delta, and the stopper is gamma. `Q3.aux1` is left free. All wiring is prepared before the first input; the initial universe is valid and has no active pairs.

Every further stage `k>=4` repeats a delta clock on the previous gate's auxiliary 2, protecting another gamma gate principal, and attaches its gamma gate auxiliary 1 to an independent delta-anchor/delta-receiver output lane. This scales initial geometry with the maximum predeclared number of messages.

### Fixed external packet, stages 2 and onward

The host always manufactures three agents: `M` with variable gamma/delta symbol; fixed `Hγ` gamma; fixed `Hδ` delta. The internal packet has only two wires:

- `M.aux1 — Hδ.principal` (port indices `0–5`)
- `M.aux2 — Hγ.principal` (indices `1–2`)

The helpers' auxiliaries are free, so the packet is dormant until contact. The host physically connects **only** `M.principal` to the **same predeclared gate principal** for that stage in all possible histories. The packet geometry never depends on an earlier bit or the current symbol. The only input-symbol dependence is the externally supplied gamma/delta label on `M`.

First input still uses the inherited host payload assignment and original head/carrier contact. Both stage-2 and stage-3 physical gate IDs remain identical across all independent words of a fixed-depth experiment (subject to deliberate experimental graph relabeling).

### Native release mechanism

After the first message `T.principal` is free, while `V.principal` is still protected through `Q3.aux2`. Contact of stage-2 packet to `T` creates a native active pair. In all four binary two-message histories, the original kernel consumes the clock `Q3` in its subsequent native rewrites. The downstream gamma `V` survives; its principal becomes free at that native stage, not at host contact. Its gate stays free until message three.

After third-message contact, the same architecture can consume the stage-4 clock and free a stage-4 gate. Subsequent native contacts follow the same pattern, each writing a distinct existing output receiver. No physical receiver or output bit is rewritten by the host, and each earlier lane is unchanged by later native steps. Each world is quiescent at every stage boundary.

## Exact three-message truth table

Use G = gamma and D = delta. Observations are the **physical endpoint symbol and port class** connected to the stage's receiver auxiliary. Stage 1 = original `R.aux2`, stage 2 = original `R.aux1`, stage 3 = new `R3.aux1`.

| Three-message word | Stage-1 output | Stage-2 output | Stage-3 output |
|---|---|---|---|
| GGG | delta aux2 | gamma principal0 | gamma principal0 |
| GGD | delta aux2 | gamma principal0 | delta principal0 |
| GDG | delta aux2 | delta principal0 | gamma principal0 |
| GDD | delta aux2 | delta principal0 | delta principal0 |
| DGG | delta aux1 | gamma principal0 | gamma principal0 |
| DGD | delta aux1 | gamma principal0 | delta principal0 |
| DDG | delta aux1 | delta principal0 | gamma principal0 |
| DDD | delta aux1 | delta principal0 | delta principal0 |

All 8 codes are distinct. The three-message gate was protected after both first-input branches, became free only during second native computation, and accepted the third packet without any bit-dependent internal host routing. Each of the 8 third contacts independently changed the stage-3 receiver via genuine native rewrites, preserving stage-1 and stage-2 tokens.

## Fourth-input extension and finite depth enumeration

A second identical prebuilt clock/gate/output-lane unit allows the third message to release a fourth gate. All 16 four-message binary words produce distinct four-lane terminal observations, with actual native receiver changes at every stage and no alteration to preceding lane tokens. Every fourth message genuinely contacts the released stage-4 gate; this is **not** merely detection of an unattached free principal.

| Prebuilt message length | All binary words independently run | Distinct terminal observations | Earlier lanes unchanged | Native stage-to-stage release |
|---:|---:|---:|---|---|
| 3 | 8 | 8 | Yes | Yes |
| 4 | 16 | 16 | Yes | Yes |
| 5 | 32 | 32 | Yes | Yes |
| 6 | 64 | 64 | Yes | Yes |
| 7 | 128 | 128 | Yes | Yes |
| 8 | 256 | 256 | Yes | Yes |
| 9 | 512 | 512 | Yes | Yes |

**The count of tested histories is 1,016, not 1,016 independent circuit designs.** Each history starts in a fresh copy of the appropriate prebuilt finite-depth world. Depths 3 and 4 retain complete native event logs and state snapshots; depths 5–9 retain recomputable result summaries to limit release size. This is an enumeration up to depth 9, not proof of an infinitely scalable native architecture.

## Finite topology search and selection provenance

An exhaustive bounded local family varied the *one* prebuilt stage-3 clock symbol (gamma/delta), protected gate symbol (gamma/delta), and clock-to-gate auxiliary connection (1/2), combined with all labeled partial matchings of stage-2 packet noncontact ports using one or two fixed gamma/delta helpers. Internally active helper principal pairs were disallowed (they would compute before the packet arrives).

| Predicate | Candidate designs |
|---|---:|
| Total enumerated (including premature activity) | 24,864 |
| Excluded for precontact helper principal–principal pair | 2,432 |
| Dormant eligible candidates | 22,432 |
| All four second histories release a surviving protected gate and natively change stage-2 output while preserving stage-1 | **12** |
| Same, with four distinct final two-message observations | **12** |

This enumeration is **complete only for this restricted local clock/gate/packet family**, not for all possible Genesis circuits. The chosen simple witness uses delta clock, gamma gate, clock auxiliary2, helpers gamma/delta and packet shape `((0,5),(1,2))`.

## Causal controls and robustness

- **Stage-2 sham:** 4 reconstructed two-word histories; packet manufactured but not attached. No native activity, no receiver change, and third gate remains protected in 4/4.
- **Stage-2 decoy:** 4 reconstructed histories; the identical packet contacts a separate prebuilt isolated delta decoy instead of stage-2 gate. Eight aggregate native rewrites occur; original receiver remains unchanged and third gate remains protected in 4/4.
- **Final-stage sham and decoy:** all 16 four-word histories are independently reconstructed; the previous receiver output is unchanged in all 16 sham and all 16 decoy runs. Decoy contacts produce 32 aggregate native rewrites; sham produces none.
- **Scheduling/agent-ID relabel:** 58/58 tested conditions pass all four-message distinctness, gate arming, native causality, quiescence, and preservation criteria. Cases are `min`, `max`, 24 seeded random schedulers and 32 independent relabelings, not all possible schedulers or relabelings.

## Source integrity, native replay and reproducibility

The G-039 baseline release's 387 manifested files are inherited byte-identically, as are all 120 previously pinned Python modules and the founding `genesis_kernel.py` (SHA-256 `67ae1afcbac32ca8d6422c95c331dfda5bba367cda8d6d4cfd2b85b9cec1ace2`). The G-040 release manifest SHA-256-checks the release's own files. The independent verifier replays every native rewrite recorded for all 8 three-message and 16 four-message trajectories directly through the *original* `Universe.rewrite`, comparing rule names, state hashes and complete final states after each stage. External host contacts are retained as explicit state boundaries and never counted as native rewrite events.

```bash
python -m unittest -q test_g040
python g040_verify_package.py
python g040_verify_package.py --full
python g040_cascade.py
python g039_verify_package.py
```

### End-to-end regression execution

All inherited and newly added unit tests passed in the current working environment: **330/330** in the early group, **143/143** in the middle group, and **387/387** in the recent group including the 40 G-040 tests, for **860/860** successful assertions at the test-case level. The early inherited tests produced nonfatal SQLite `ResourceWarning` messages about unclosed connections. These are recorded as an inherited resource-hygiene limitation, not treated as test failures. The G-040 package verifier passed both its default and its `--full` recomputation modes.

## Precise conclusion and G-041 objective

**Established:** a prebuilt, physically fixed stage-2 input node can be natively armed after the first message; a *different* predeclared third gate stays protected through stage one and is freed **only by the second message's native computation** in all four two-message histories; three-input and four-input terminal discrimination is genuinely causal; later finite stages extend the scheme through nine bits when corresponding circuits are prebuilt.

**Not established:** a single physical port reused without consumption for every input; endogenous construction/sensing/manufacture/contact of input packets; a self-renewing gate created from bounded hardware; native growth of unbounded storage; a time-robust autonomous continuous conversation; or life, intelligence, cognition, or independent computational inhabitants. The old fixed-receiver principal-port obstruction from G-038 is not repaired—it is bypassed using additional receiver lanes, many of which end in absorbing principal tokens.

**Next falsifiable G-041 objective:** replace the length-proportional, host-preconstructed gate/output-lane chain with a **resource-bounded reusable interface**, and test whether a circuit can accept a further input *after* completing all previously promised messages **without a newly prebuilt gate or output register**. Preserve the same external packet geometry and physical interface constraints. If native-only recycling fails, quantify the obstruction, exact resource cost and what native mechanism would be required; do not treat finite depth alone as spontaneous regeneration.
