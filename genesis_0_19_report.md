# Genesis G-019 — Communication Without Saturation

**Date:** 2026-11-22  
**Status:** executed; result is negative for seven-response communication  
**Baseline:** Genesis Seed 0.18, retained unchanged  
**Native universe:** gamma / delta / epsilon with the original six interaction rules

## Question and success criterion

Can one *surviving, fixed* receiver record at least **seven consecutive native-law output changes** in a single evolving world, each caused by a new delta input, without any receiver reset, special repair rule, or numeric-node-ID-dependent source selection? A qualifying receiver must have its same two auxiliary ports throughout the seven pulses. We also require each round's actual delta response to differ from gamma and epsilon counterfactuals for any selected witness.

This is a laboratory protocol, not a claim of autonomous messages: external input nodes are attached by the experiment harness. G-018 had found four consecutive changes, but its nearest-source policy could break equal-distance ties by arbitrary numeric node ID. G-019 removes that source-selection dependency in the new protocol.

## Source-selection method

For each quiescent world, find all reachable gamma agents with free principal ports. Select the one at shortest graph distance from the already fixed receiver. If distances tie, refine nodes by **five iterations of port-labeled, symbol-aware graph-neighborhood hashing**, rooted at the fixed receiver. Select a unique minimum fingerprint. If two candidates remain structurally indistinguishable, stop rather than choosing by numeric ID. This rule is invariant under relabeling of existing agent IDs, conditional on the same already selected receiver, the same quiescent starting graph, and the same rewrite schedule. The hash is used only in the laboratory input-selection policy and does not enter the native universe.

**Important limitation:** the initial world's prequiescence and the exploratory choice of the receiver are inherited from the G-018 script and can depend on node numbers. The two selected witnesses are then held fixed and separately renumbered to test the stated per-run property. G-019 does *not* establish end-to-end invariance of the whole candidate-generation pipeline.

At each pulse, the world receives one new delta agent attached externally to the selected free gamma principal. The world then runs solely the unchanged six native rewrite laws to quiescence. We read both ports of the same existing receiver. Only rewrites, never the input attachment itself, may count as changes. The first unqualified round ends the **consecutive** response streak.

## Six disjoint fixed-family screens

| Group | Initial agents | Indices | Generated | Eligible | 3-round streak | 4-round streak | 5-round streak | 7-round streak |
|---|---:|---|---:|---:|---:|---:|---:|---:|
| Exploration | 9 | 36000–38047 | 2,048 | 1,343 | 3 | 0 | 0 | 0 |
| Exploration | 13 | 36000–38047 | 2,048 | 1,565 | 3 | **1** | 0 | 0 |
| Exploration | 17 | 36000–38047 | 2,048 | 1,646 | 7 | 0 | 0 | 0 |
| Exploration | 21 | 36000–38047 | 2,048 | 1,642 | 1 | 0 | 0 | 0 |
| Holdout | 13 | 50000–52047 | 2,048 | 1,542 | 2 | 0 | 0 | 0 |
| Holdout | 21 | 50000–52047 | 2,048 | 1,605 | 3 | **1** | 0 | 0 |
| **Total** | | | **12,288** | **9,343** | **19** | **2** | **0** | **0** |

Each random-world group uses the inherited Genesis explorer and the new source policy. The 13- and 21-agent holdouts were run on disjoint index ranges after selecting the G-019 protocol. Group sizes were not selected for a statistical population estimate; no confidence interval about "all mathematical worlds" is warranted.

**Result:** two four-response candidates, zero qualifying five-, six-, or seven-response candidates. This is a restricted finite-search result, not proof that any such channel is impossible.

## Two verified witnesses

| World index | Initial generator agents | Fixed receiver | Qualifying consecutive rounds | ID relabel checks | Native rewrites across 7 inputs |
|---|---:|---|---:|---:|---:|
| 37726 | 13 | node 3, ports 1 and 2 | **4** | **64/64** | 13 |
| 50574 | 21 | node 3, ports 1 and 2 | **4** | **64/64** | 16 |

For both witnesses, the first four delta results differ from the corresponding gamma and epsilon alternative outputs tested from the exact same pre-round graph. No-input worlds are quiescent. Neither external attachment directly edits a receiver readout. Minimum-ID, maximum-ID, and eight sampled random native rewrite schedules produce the same seven-round output sequences. These are finite sample checks, not a full proof of confluence.

After round four, both observed receiver ports have a peer on a **principal** port, and output changes stop even though later inputs continue to cause native computation. Both seven-input histories are hash-chained and replayable. The event archive includes **43 entries:** **14 external inputs** and **29 native rewrites**. It separately archives 24 (2 witnesses × 4 rounds × 3 symbols) counterfactual input outcomes.

## New theoretical result: receiver-port absorption

For a **surviving receiver** and a fixed auxiliary port, two native configurations are absorbing with respect to future *native rewrites*:

- **Free auxiliary port.** The rewrite rules only reconnect external endpoints that were attached to the consumed active pair. An entirely free port is not in any such boundary, so native rewrites cannot attach a new edge to it.
- **Auxiliary port connected to a different agent's principal port.** That peer principal port is already connected to the receiver's auxiliary. Because only principal-to-principal connections are active pairs, the peer cannot be consumed by any native rewrite while the receiver survives. Thus that connection persists.

Therefore the number of nonterminal auxiliary-to-auxiliary connections available at any *fixed surviving* receiver cannot increase by native rewrites alone. It can stay constant or decrease. This **does not** establish a universal four-message bound: an auxiliary-to-auxiliary connection may change repeatedly while remaining nonterminal, e.g., through same-symbol annihilation. It establishes that once both fixed auxiliary ports have entered an absorbing class, neither port can spontaneously reopen without receiver replacement or an external graph edit.

We independently tested this property on **1,024 freshly generated worlds**, spanning **13,918 native rewrites**, all six native rule classes, and **238,793 individual absorbing-port checks**. No violation was found. The argument above is grounded in the rewrite code and is stronger than the empirical sampling, but applies only to native rewrites and a receiver that is not consumed.

## Targeted mutation searches

Two additional exploratory searches changed only **initial graph configurations**, never runtime rules:

1. Near three G-018 four-response witnesses: 4,500 attempted mutations per witness (13,500 attempted). The best observed native output streak with G-018's old numeric-distance tie-break remained **four**. Those historic witnesses show only **two** consecutive responses when re-evaluated with the new structural source policy.
2. Near G-019 witness 37726: 12,000 attempted graph mutations, of which **10,745 produced valid evaluable variants**. Exactly **2,220** of those yielded a four-response streak, and **none exceeded four**. These are highly correlated local variants, not new independent world discoveries.

Because graph editing occurs **before** each experimental run, this is a search of initial conditions, not an organism's own capacity to alter or repair its connections.

## Controls, integrity, and limitations

- No modification of any inherited Genesis source module; the founding kernel SHA-256 remains `67ae1afcbac32ca8d6422c95c331dfda5bba367cda8d6d4cfd2b85b9cec1ace2`.
- Four response rounds are input-dependent, with gamma and epsilon alternatives and a no-input control.
- Identical receiver identity across pulses; input opportunities selected without numeric ID-based tie breaking.
- Full state evolution and external inputs are recorded separately and replayed by a second interpreter of the event archive.
- The selected worlds still process only repeated **delta** laboratory injections, not arbitrary multi-symbol sequences; receiver output is a passive two-port observation, not a separately emitted autonomous token.
- The finite search, graph sizes, one particular generator and observation rule do not justify a universal mathematical nonexistence claim.

## Conclusion and G-020 hypothesis

G-019 did **not** reach seven successive messages. It does demonstrate that a fixed receiver with two output ports and no externally constructed output resets can produce four controlled, causally distinct responses under a source-selection rule that survives ID relabeling. More importantly, it isolates an absorbing-state constraint: free or principal-terminated receiver output ports cannot become reusable through the founding native rewrites unless the receiver disappears, or an external graph edit intervenes.

**G-020 should investigate nonabsorbing communication geometries with explicit readout persistence criteria**, possibly including circuits in which a receiver's auxiliary-to-auxiliary links are redirected repeatedly by annihilation while *remaining* auxiliary-to-auxiliary. A defensible success must show at least seven causal messages at the same receiver, with unlocked output after the fourth message and repeatability on untouched holdouts. Adding ports or external reset mechanisms without causal evidence would not meet this criterion.
