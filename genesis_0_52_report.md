# Genesis 0.52 — Modular logic isolation and the auxiliary-context barrier

**Research date:** 2026-11-23  
**Founding mathematical laws:** unchanged gamma, delta and epsilon interaction-combinator rules in `genesis_kernel.py`.  
**Outcome:** a reproducible **failure of a stricter symbol-only modularity criterion** for the G-051 circuit. A one-wire topological partition is real, but is not a sufficient test of message isolation.

## 1. Question and success conditions

G-050 established a deterministic native-born two-input NAND carrier, and G-051 joined its source computation to a third input in a finite 12-agent circuit with the terminal readout of `NAND(NAND(A,B),C)`. The new question is whether those gates can be treated as independent, context-insensitive modules. A clean interface needs (i) a single declared communication boundary; (ii) a correct gamma/delta carrier for both first-stage output values; (iii) second-stage behavior determined by the carrier symbol and the independent second-stage input, not by unmentioned physical links back into the source; and (iv) native execution with no host-created contacts after initialization. A native XOR composed of isolated NANDs would be a stronger target.

G-052 does **not** certify (iii). Its tests distinguish *topological separation at time zero* from *semantic separation when the signal arrives*.

## 2. A formally checkable initial partition

The original G-051 circuit's 12 agents divide into two six-agent regions:

- Sender `S = {1,2,5,6,7,8}` contains the independent initial A and B symbols. It has **7 internal wires** and contains the only initial active principal pair, agents `(1,2)`.
- Receiver `R = {3,4,9,10,11,12}` contains C, its helpers and the terminal register. It has **5 internal wires**, starts without an active pair, and its output-register observation is fixed at `linked(delta, auxiliary port 1)`.
- The **only original crossing wire** is `S:(2,aux2) <-> R:(3,principal)`. Thus there are `7 + 5 + 1 = 13` initial wires.

The exact partition is checked against every edge in `g051_composition.COUPLED_EDGES` rather than inferred from drawings. All eight three-symbol worlds use the same 13 wires; only three initial agent types vary. Without any subsequent host operations the native kernel produces the complete inherited three-input NAND-of-NAND truth table. This is a *structural modularity witness*, not a complete component interface.

## 3. The first-arrival causal test

Just before the first G-051 receiver interaction, a **native-born** gamma or delta carrier has reached the receiver's principal port. Inspection of its two auxiliary ports shows **both occupied in every one of the eight worlds**. These ports carry additional wire relationships into the ongoing mathematical computation. The symbol observed at first arrival always equals `NAND(A,B)`.

In an explicitly counterfactual experiment, the host severs both wire pairs attached to that carrier's auxiliary ports immediately before the same native receiver interaction. All other initial symbols, initial wiring, event selection logic and kernel rules remain unchanged. This is a surgical *research intervention* — two host disconnections, not an operation permitted by the native-only execution criterion. After it, the original `Universe.rewrite` is again the only dynamics.

| Initial inputs | First carrier | Native-only terminal | Auxiliary-severed terminal |
| --- | --- | --- | --- |
| GGG | D | G | **D** |
| GGD | D | G | **D** |
| GDG | G | D | D |
| GDD | G | G | G |
| DGG | G | D | D |
| DGD | G | G | G |
| DDG | G | D | D |
| DDD | G | G | G |

For GGG and GGD the final result changes despite the principal pair having the same two symbols at the moment the auxiliary wires were severed. The other six terminal bits remain the same; several complete resulting native graphs can still differ. This establishes **context sensitivity under a precise intervention**, not a claim that two extra independent bits were encoded on those wires.

The eight native-only worlds executed **104 native rewrites** in total. The eight controls executed **81 native rewrites**, plus 16 explicitly counted host disconnections. Both groups are independently replayed, with the interventions reproduced at the recorded event boundaries. An additional **192 baseline scheduler trials** all retained the expected readouts. These are finite empirical checks, not universal confluence.

## 4. Bounded sender search

A complete enumeration of the `2^7 = 128` deletion masks over seven optional original G-050 sender edges was tested. The mandatory starting interaction and declared receiver contact remained present. For each candidate, all four A/B input combinations were evaluated at the **first** native-born carrier-to-receiver active pair, before the receiver rewrote. The result must match the NAND carrier type for every input, and the carrier's auxiliary ports must both be free to qualify as a symbol-only output.

**Two** sender masks preserved all four correct native-born NAND carrier values: retain all edges or delete only original edge index 1. **Neither** produced a free-auxiliary carrier; each first carrier kept both auxiliaries occupied in all four worlds. This establishes a negative only for these exact edge-deletion variants of the inherited sender.

## 5. Bounded isolated-receiver search

An additional family of **8,064** G-051-derived small receiver configurations was tested with a manually supplied, **initially connected** gamma/delta carrier whose two auxiliary ports were *free*. A distinct second input C was independently varied between gamma and delta, giving four input worlds for each configuration. No runtime host connections were introduced. The receiver's register started as the same delta-auxiliary linked observation in all four worlds.

The 64 core symbol/port variants and 8,000 deterministically seeded single-extra-wire variations yielded two four-row terminal observation signatures: `DDGD` (3,700 candidates) and `DGDD` (4,364 candidates), in word order GG/GD/DG/DD. **None** matched NAND's `DGGG`.

This is a narrow search: it does not cover arbitrary net sizes, topology permutations, all receiver placements, multiple relay layers or all possible input protocols. A missing witness in this family is *not* a general impossibility theorem.

## 6. Experimental integrity and alternative explanations

The baseline has no runtime `new_agent` or `connect` calls by the host. Every native-born carrier was identified against the original agent set and matched to its creation event in the native event ancestry. The counterfactual explicitly records two reciprocal wire removals at receiver arrival. Replays check full pre/post SHA-256 state digests at every rewrite, rule names, newly allocated IDs and newly activated principal pairs. Founding-file hashes are checked against the inherited `SOURCE_INTEGRITY_0_37.json`. The archive is copied from the sealed G-051 release rather than an edited working-directory snapshot.

The new G-052 targeted test suite passed **24/24** tests; the complete disjoint regression suite passed **1,447/1,447** tests across six groups. The older early group continues to emit inherited nonfatal SQLite warnings. These test outcomes establish implementation consistency, not a general theorem about all possible port graphs.

The controlled isolation test cannot by itself tell whether all dependency comes from auxiliary content, remaining source execution, or their interaction. It *does* rule out the claim that the terminal truth follows solely from the incoming carrier's gamma/delta symbol in the tested physical context. The two bounded screens give convergent negative evidence within restricted families but are not a proof of non-existence.

## 7. Conclusions and next objective

**Established:** (a) one-edge, two-region initial decomposition; (b) native-only first-stage carrier delivery; (c) exact two-auxiliary sensitivity in 2/8 of the inherited truth-table worlds; (d) no clean sender or full NAND decoder found in the stated bounded families; and (e) full replayability of native versus external interventions.

**Not established:** context-independent NAND gate composition, a canonical free-auxiliary carrier interface, native XOR assembled from NANDs, autonomous circuit design, or open-ended replication. The G-051 finite NAND-of-NAND truth table remains valid on its original physical net; G-052 refines how strongly one may interpret that fact.

**Proposed G-053:** search for a native *message normalizer*: a bounded interaction-combinator transducer that consumes a context-bearing gamma/delta carrier, generates an output whose observable symbol is preserved, and removes every auxiliary dependence on the sending region. A decisive witness would be connected to two independently specified downstream receivers and pass the NAND truth table in both with the same interface contract, without runtime host actions.
