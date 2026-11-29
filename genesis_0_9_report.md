# GENESIS — G-009: Label-equivariant contact and causal recovery controls

**Date:** 2026-11-22  
**Status:** Executed in the primary research environment; all results reproducible from the included code and files.  
**Conclusion:** A damaged functional graph can regain its externally measured input/output discrimination after a lawful experimental contact, but the observed restorations do **not require supplied material**. No material-dependent repair, autonomous assimilation, self-maintenance, reproduction, or life was demonstrated.

## Hypothesis and design

G-008 found that the previous contact rule chose pairs using numerical node IDs, which changed results under renaming. G-009 tests a contact operator with **physical port marks** that are sampled independently of node IDs, preserved through relabelings, and passed on to newly created graph agents using a deterministic local rule. At each encounter it assigns a seeded priority to each pair of eligible free ports in different components at the same lattice site and joins the lowest-priority pair. Rewrite scheduling uses similar priorities attached to physical ports. Six original combinator rewrites remain unchanged.

This is *equivariant to bookkeeping-ID renaming when physical marks and interface anchors are carried along*. It does **not** establish that outcomes are independent of random physical microstates or that the original G-006 law was intrinsically label-independent. The actual tests use colocated graph components (`mobility=0`), so geographic diffusion is not exercised here. Damage, resource supply, contact and assay probes remain externally configured experiments, not abilities of organisms.

## Predeclared function and damage

The baseline is the independently discovered G-007 seed 141, eight-agent network, with free input `(2,0)` and output `(8,2)`. The functionality measured is a three-probe truth table after up to 32 native rewrites:

| Input | Output node removed? |
|---|---|
| Gamma | No |
| Delta | No |
| Epsilon | Yes |

Both min-ID and max-ID assay rewrite schedules agree for this reference. Removing internal node 5, or four other internal nodes, removes the distinction; the probes all leave the output present in the damaged world. This is an operational input/output function, not proof of organism-level fitness. The probe interface is chosen externally and output removal is an irreversible signal, not a repeated computation on the same instance.

## Experimental arms

For each damaged graph and candidate physical port-mark seed, we compare:

1. **H1 supplied:** add gamma/delta/epsilon externally, allow port-mark contact, then native rewrites.
2. **H0 isolated:** supply the *same* external material and run the *same* number of encounter opportunities, but disable contact edges.
3. **Sham contact:** allow the damaged fragments to encounter and rewrite with **no external material supplied**.
4. **Untouched reference and damaged baseline:** determine whether there was a function to lose and whether damage actually removed it.

The schedule is 1–3 resource pulses, up to 12 rewrites per pulse, 16 randomized physical mark seeds, five critical node removals, three material types: **720 supplied/isolated/sham comparisons**. The material-dependence criterion requires a full restoration in H1, not H0, not sham, at least one contact and at least one native rewrite involving resource-derived ancestry. These outcome rules are deliberately stricter than counting additional rewrites.

## Initial screen

| Measurement | Outcome |
|---|---:|
| Paired protocol combinations | **720** |
| Contact edges in H1 trials | 1,440 |
| H1 trials with at least one resource-mixed rewrite | 151 |
| Apparent restoration passing H1 vs H0 plus mixed ancestry | 7 |
| Sham conditions matching the reference function | 45 |
| **Restorations requiring supplied material after sham control** | **0** |

All seven apparent resource-assisted matches cluster around **damage of node 5**, mostly physical mark seed 12, multiple material types and pulse counts. These are not seven independent biological events.

The decisive witness: after removal of node 5, **one encounter with no supplied material** adds a connection between two surviving fragments and restores the full reference input/output truth table. If epsilon material is supplied, the same function is already restored after the first pulse—**before any mixed-origin native rewrite occurs**. With two pulses, a resource-mixed rewrite can occur, but the functional restoration cannot be attributed to it: the sham arm had already succeeded. H0, with the same supplied epsilon but no contact, does not restore the function.

The apparent 'resource assisted' recovery was thus an **experimental-contact reconnection of surviving fragments**, not regeneration of the removed node or constructive assimilation. This is still a meaningful property of the experimental contact extension, but it is not a demonstration of an autonomous organism repairing itself.

## Independent holdout

After selection, a further **720 trials** used **240 previously unused physical mark seeds (16..255)** for damaged node 5, all three resource types, two pulses. For each material:

| Resource | Apparent H1/H0 + mixed ancestry matches | Sham matches | Material-dependent restorations |
|---|---:|---:|---:|
| Gamma | 1 | 27 | **0** |
| Delta | 1 | 27 | **0** |
| Epsilon | 3 | 27 | **0** |

The 27 sham matches are the **same 27 mark seeds** evaluated under each material type, not 81 independent sham recoveries. In every apparent H1 recovery, the sham control also recovered the reference function. This holdout does not support an external material-assimilation claim.

## Numerical-ID equivariance

- 64/64 node-ID relabelings of one chosen marked-world rewrite sequence produced **identical physical-marked graph signatures** after contact and native rewrites.
- 64/64 relabelings of the selected seed-141, node-5-damaged, two-pulse epsilon experiment preserved the measured function, physical-marked graph signature, contact count and resource-mixed rewrite count. The test implementation executes this under explicit ID remapping of both the graph and input/output anchors.
- This establishes a stronger independence from arbitrary *bookkeeping IDs* than the former lexicographic contact choice; it is a finite, tagged-state equivariance test, not a proof for all graphs or all future rule compositions.

## History integrity and implementation

- **109/109 automated tests** passed (93 inherited, 16 new tests).
- Three independent SQLite witness worlds (`sham`, `supplied`, `isolated`) preserve initial physical marks, every explicit supply, every experimental encounter, and every native rewrite. All histories replayed and verified against stored state hashes and event hash chains.
- The G-009 JSON report includes all 720 initial trials, the separate 720-trial holdout, 64 numerical relabel results, and the three witness archive records. The command-line verifier recomputes the screen and holdout and checks witness replay; manifest tampering is rejected.
- The original `genesis_kernel.py`, `genesis_contact.py`, `genesis_exchange.py`, `genesis_assimilation.py`, and inherited tests are byte-for-byte unchanged from Seed 0.8.

## Limitations

1. A contact edge is supplied by an **additional proposed law**, not by the three-symbol/six-rule closed kernel. With the closed kernel alone, separated components cannot join.
2. The sham effect may be a direct bypass across an experimentally severed topology. No missing graph node was demonstrably regenerated.
3. Output loss is a one-shot indicator measured on independent assay copies; no continuously reusable functional organ was demonstrated.
4. Marks are external random physical microstate variables, not intrinsic mathematical structure. Equivariance is measured **with marks preserved** across numerical renaming.
5. All root inputs, damage, contact opportunities, and supplied materials are externally generated. There are no autonomous organisms or agents.
6. Failure in these finite searches is not a proof that resource-dependent recovery is impossible under the laws.

## G-010 proposal — material necessity under spatial separation

Prevent damaged fragments from simply joining one another: place them at distinct sites with no direct overlap, while supplying free graph material through a neutral spatial channel. Require a material-derived replacement pathway, prove the output function fails in an otherwise identical resource-ablated sham, and validate repeated operation across new physical microstates and schedules. Also test richer, reusable readouts rather than node-erasure events. **Do not create a special repair rule.**
