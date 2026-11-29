# Genesis G-020 — Nonabsorbing Communication Architecture

**Date:** 2026-11-22  
**Result:** original-law nonabsorbing port-transition mechanism identified and tested; **seven-message objective not achieved**  
**Baseline:** untouched Genesis Seed 0.19, including the three primitive gamma/delta/epsilon agents and six native rewrite rules

## Research question

Can a persistent mathematical receiver accept seven successive, externally supplied and distinguishable input messages, without a special output reset and without losing its capacity to receive new signals? G-019 found two four-response witnesses but identified absorbing free or principal-terminated receiver output ports. G-020 targets the remaining possible class: auxiliary-to-auxiliary receiver connections.

## Original-law necessary condition

For a receiver node that *survives* a native rewrite, its auxiliary-port edge can change only when the node at the other end of that edge belongs to the consumed active pair. The original six rule classes allow these outcomes:

1. **Gamma–delta commutation:** each old auxiliary boundary becomes connected to a newly created **principal** port. If the receiver was attached to that boundary, the receiver port is now principal-terminated, absorbing further native changes while the receiver survives.
2. **Gamma–epsilon or delta–epsilon:** erasure propagates newly created epsilon **principal** ports to the surviving external boundary, likewise absorbing the receiver connection.
3. **Gamma–gamma or delta–delta annihilation:** the auxiliary boundaries are rejoined to each other. Depending on the other boundary, an affected receiver port can become **free**, **principal-terminated**, or **remain connected to an auxiliary port**. Only the last case permits the receiver's connection to change while retaining native rewritability.
4. **Epsilon–epsilon:** there are no auxiliary boundaries to redirect.

Therefore any *observable* change to a surviving receiver auxiliary connection **from auxiliary-to-auxiliary to another auxiliary-to-auxiliary connection** must arise through gamma–gamma or delta–delta annihilation. This is a structural necessary condition for repeated unsaturated port changes, not a sufficient condition for seven-message communication. Minimal constructed examples demonstrate both permitted cases without modifying the rewrite laws.

### Native-law audit

The independent 1,024-world audit tested **20,293** native rewrites and recorded:

| Receiver-port event | Count |
|---|---:|
| Nonabsorbing observable changes | **4,307** |
| Via gamma–gamma annihilation | 1,846 |
| Via delta–delta annihilation | 2,461 |
| Nonabsorbing changes via any other rule | **0** |
| Transitions from mutable to absorbing | 40,575 |
| Attempts to reopen free/principal-absorbing ports | **0** |

The audit monitored all surviving agent auxiliary ports on each rewrite, not only the best witnesses. The theoretical statement is conditional on native-only steps and the survival of the same receiver, and excludes external contact/reconnections.

## New search: five disjoint initial-world cohorts

All 5,120 starting configurations were run using the unique-nearest, structurally distinguished G-019 source policy and **eight** consecutive delta inputs to expose saturation beyond the seven-response goal.

| Cohort | Initial agents | Worlds | Eligible | 2 responses | 3 responses | 4+ responses | 7 responses |
|---|---:|---:|---:|---:|---:|---:|---:|
| Exploration (75,000–76,023) | 17 | 1,024 | 820 | 75 | 2 | 0 | 0 |
| Exploration (77,000–78,023) | 21 | 1,024 | 803 | 74 | 3 | 0 | 0 |
| Exploration (79,000–80,023) | 25 | 1,024 | 842 | 55 | 0 | 0 | 0 |
| Holdout (85,000–86,023) | 13 | 1,024 | 744 | 65 | 3 | 0 | 0 |
| Holdout (87,000–88,023) | 21 | 1,024 | 797 | 75 | 5 | 0 | 0 |
| **Total** | | **5,120** | **4,006** | **344** | **13** | **0** | **0** |

The 2-response column counts worlds with *at least two* qualifying consecutive responses (including those listed in the 3-response column), not exactly two. This screen is independent of the original G-019 indices and is not a claim about all combinator graphs.

## Directed initial-graph variation

Starting from the two prior four-response witnesses (G-019 indices 37726 and 50574), two searches each attempted **7,000** graph mutations. Of 14,000 attempted mutations, **12,579** yielded evaluable graphs. A frontier-aware fitness favored an unlocked receiver after successful pulses; the algorithm never changed the native rewrite laws or repaired any receiver during a trial. Neither lineage exceeded four consecutive responses.

| Parent | Attempted mutations | Valid variants | Highest response streak |
|---|---:|---:|---:|
| 37726 | 7,000 | 6,230 | 4 |
| 50574 | 7,000 | 6,349 | 4 |

Mutations are correlated variations of initial conditions rather than 12,579 independent discoveries. The observed plateau may reflect the local search operator, the source protocol, and the limited computational budget, not a universal mathematical upper bound.

## Alternative input sequences

For four selected worlds (indices 37726, 50574, 75574, 77389), a depth-limited, exhaustively branched **gamma/delta/epsilon** input-prefix search tried every immediately qualifying successor at each depth. A failed prefix was pruned because the target requires consecutive success from input one. A total of **255** prefix trials were evaluated (78 + 63 + 57 + 57). Maximum consecutive streaks were **4, 4, 3, 3**. No qualifying path reached five or seven rounds.

This only excludes qualifying seven-round sequences for these four worlds under the declared source policy and input vocabulary; it does not exclude other geometries, different world types, or different externally chosen attachment policies.

## Replay and controlled witness confirmation

Three replayable histories are archived: the previous four-response witnesses 37726 and 50574, and a new three-response candidate 75574. They include **67** hash-chained actions: **24** external input attachments and **43** original-law rewrites. The selected delta responses at every qualifying round differ from both gamma and epsilon alternative input results when branched from the **same pre-round world**; quiescent no-input controls do nothing. Receiver identity is held fixed. All three witnesses reproduce their output sequences across 64 node-ID relabelings each (192/192).

G-020 does not change the previously observed four-response capability. It identifies why certain receiver changes are reusable and which original-law transformations must be involved in any attempt at nonabsorbing communication.

## Integrity and limitations

- `genesis_kernel.py` retains SHA-256 `67ae1afcbac32ca8d6422c95c331dfda5bba367cda8d6d4cfd2b85b9cec1ace2`.
- All **62** inherited Python modules match the prior seed byte-for-byte.
- The assay's source selection is node-ID independent for its verified selected worlds, but the inherited initial generator and receiver choice may still depend on node IDs.
- Observing a receiver's edge topology is a passive laboratory readout, **not** a message emitted through a dedicated self-maintaining output interface.
- Activity, graph growth, nonabsorbing local rearrangement and finite communication do not establish autonomous maintenance or life.
- Seven responses were **not found** in this bounded search. The structural necessary condition does not prove impossibility.

## G-021 objective

**Find a lawful, repeatable auxiliary-annihilation cascade with a receiver port that remains auxiliary-connected after each message.** Start by testing controlled reusable subcircuits and compositional graph structures, then compare them to random and mutated graphs. Preserve separate labels for externally supplied inputs, prebuilt mathematical structure, and fully autonomous operation. Require at least seven distinguishable consecutive messages and an unlocked receiver at the end. Report failures and source-policy dependencies explicitly.
