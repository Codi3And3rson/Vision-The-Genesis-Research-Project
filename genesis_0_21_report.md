# Genesis G-021 — Constructive Annihilation Cascades

**Date:** 2026-11-22  
**Status:** Executed in the isolated Genesis laboratory; seven native receiver changes demonstrated, but the original seven-*independent-message* milestone **not achieved**.  
**Baseline:** Genesis Seed 0.20; all inherited Python source preserved; original gamma/delta/epsilon six-rule `Universe.rewrite` unchanged.

## Research question

Can we compose the nonabsorbing gamma–gamma and delta–delta annihilations identified in G-020 into a repeatable mathematical circuit, without adding a repair instruction or a new native law? Does doing so overcome the previously observed four-change receiver plateau? Does it also establish a reusable *message* channel?

## Primary finding: a constructive, finite nonabsorbing cascade

A sequence of same-symbol annihilations can be constructed so that **every** annihilation changes the *symbol* observed at a single surviving receiver auxiliary port, while leaving that port connected to another **auxiliary port**. The symbols alternate gamma, delta, gamma, delta, and so on.

The construction uses a fixed delta receiver `R`, `N` prebuilt same-symbol pairs `(A_i,B_i)` with alternating symbols, and a terminal opposite-symbol agent `T`. For pair `i`:

- `A_i.principal` meets `B_i.principal` only when stage `i` is activated;
- `R.aux1` is initially linked to `A_1.aux1`;
- the matched annihilation transfer arm (gamma crossed: `B_i.aux2`; delta parallel: `B_i.aux1`) links to `A_(i+1).aux1`, or to `T.aux1` for the last pair;
- **native cascade mode only:** the other two auxiliary arms from stage `i` are preconnected to the two principal ports at stage `i+1`. When stage `i` annihilates, those principals become an active pair.

At step `i` the receiver port transfers to `A_(i+1).aux1`, changing its peer symbol to the next alternating symbol. The other annihilation splice activates exactly the next same-symbol pair. This inductive invariant proves that the pattern extends to any finite `N` for which sufficient initial nodes and rewrite fuel are provided. **It is not a perpetual process:** it consumes `2N` preexisting agents and leaves exactly the receiver and terminal.

The computer implementation directly checked `N = 1, 2, 7, 12, 32, 64, 96`. For each size, both starting symbols and both execution modes were tested: **28 constructed configurations** in the standard report. No extra native rule or agent symbol was introduced.

| Stages | Native cascade: lawful rewrites / output changes | Contact-gated circuit: external contact edges / lawful rewrites / output changes | Receiver afterward |
|---:|---:|---:|---|
| 1 | 1 / 1 | 1 / 1 / 1 | Survives; auxiliary-linked |
| 2 | 2 / 2 | 2 / 2 / 2 | Survives; auxiliary-linked |
| 7 | 7 / 7 | 7 / 7 / 7 | Survives; auxiliary-linked |
| 12 | 12 / 12 | 12 / 12 / 12 | Survives; auxiliary-linked |
| 32 | 32 / 32 | 32 / 32 / 32 | Survives; auxiliary-linked |
| 64 | 64 / 64 | 64 / 64 / 64 | Survives; auxiliary-linked |
| 96 | 96 / 96 | 96 / 96 / 96 | Survives; auxiliary-linked |

The two variants reach identical final world states at each matching stage count and starting symbol; they differ in how the active principal-principal connections are created.

## Two activation protocols — **not equivalent to seven independent messages**

**1. Native-cascade protocol:** the first active pair is already present in the initial graph. Its single annihilation triggers all later annihilations without any additional external changes. Seven observable receiver transitions therefore mean **one initially activated seven-step computation**, not seven messages.

**2. Contact-gated protocol:** all principal ports of the prebuilt stage pairs are initially free. The world is quiescent. For each round, an *external laboratory action* connects the two pre-existing same-symbol principal ports for the next stage. A single native annihilation then changes the receiver. The circuit does not reset or replace the receiver, but it requires the experimenter to **select** the next pair and add an edge in every round. This is a controlled contact interface, **not** the G-016–G-020 protocol of attaching a fresh isolated gamma/delta/epsilon input agent, and it is not autonomous contact. It demonstrates seven individually triggered observable transitions only under explicitly extended environmental contact semantics.

Because the next stage's symbol is already fixed in the prebuilt circuit, the source does not encode an arbitrary independently distinguishable gamma/delta/epsilon message at every round. The experiment therefore **does not satisfy the seven-independent-message G-021 target**.

## Causal controls and failed routes

1. **No-contact control:** in contact-gated mode the untouched circuit has zero active pairs and performs zero native rewrites. Merely having a prebuilt ladder is insufficient to cause a transition.
2. **Cut-gate control:** severing one native-cascade activation wire before the third stage yields exactly **2** annihilation rewrites and **2** receiver changes, not seven. The output still exists, but the rest of the circuit is inactive.
3. **Fresh isolated-agent input:** in the dormant seven-stage ladder, attaching **one isolated agent** to the first stage's free principal produces only one native rewrite. A gamma input frees the receiver auxiliary port; delta or epsilon input terminates it at a principal port. **None preserves the same changeable auxiliary connection.**
4. **Terminal extension attempt:** after the complete seven-stage native cascade, attaching any isolated gamma, delta or epsilon agent to the remaining terminal's free principal also leaves the receiver port free or principal-locked after one rewrite. **This circuit does not regenerate its capacity from new material.**

The full details of each control, including rule labels, port tokens, and classes, are in `g021_report.json`.

## Robustness and reproducibility

- **256/256 numerical-ID relabeling trials** reproduced the seven-stage receiver token traces (64 per execution-mode / starting-symbol combination). The initial graph's *roles* are preserved by each isomorphism.
- **48/48 scheduler checks** reproduced the 12-stage traces, because the construction exposes exactly one active pair at a time. These include minimum-ID, maximum-ID, and sampled random scheduler choices.
- **Four event histories** record two native-only and two contact-gated constructions, including stage-specific event kinds and SHA-256 hash-linked state transitions. Together they contain **57 events**: **38 native rewrites** and **19 separately identified external contact actions**. All four histories replay from their initial graph states using the inherited kernel, and an independent event-by-event verifier checks the tokens and port classes.
- Inherited Seed 0.20 Python modules are pinned in `SOURCE_INTEGRITY_0_20.txt` and compared byte-for-byte; the founding `genesis_kernel.py` SHA-256 remains `67ae1afcbac32ca8d6422c95c331dfda5bba367cda8d6d4cfd2b85b9cec1ace2`.
- All earlier automated tests are retained, with additional G-021 regression cases. Run `python -m unittest -q` and `python g021_verify.py --full --manifest` in the delivered ZIP.

## Interpretation

G-020's observed four-change limit is **not a native mathematical upper bound on how many times an auxiliary-connected receiver can change**. One-use same-symbol annihilation motifs can be arranged in arbitrarily long **finite** cascades, with output changes visible through the same fixed receiver and an auxiliary-to-auxiliary endpoint still present afterward.

That result does **not** demonstrate self-renewal, self-repair, memory transmission across arbitrary repeated messages, autonomous environmental encounters, indefinite activity, life, or intelligence. The circuit is hand-constructed and expends preexisting material. The extended contact mode additionally relies on externally selected edges.

## G-022 candidate objective

Convert the proven nonabsorbing *receiver transfer* motif into a **genuine input-gated communication primitive**: accept externally supplied isolated gamma/delta/epsilon agents through a stable interface, preserve the same receiver, produce causal distinguishable output **for at least seven successive inputs**, and keep at least one auxiliary-connected receiver port available afterward. Explicitly compare with the present contact-gated circuit so an environmental edge insertion cannot be miscounted as a symbol message. Test whether any such construction can regenerate its own stages from environmental material rather than consuming a prebuilt queue.
