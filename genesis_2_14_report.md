# Genesis G-214 — convergence of restoration dependencies

Date: 2026-11-29. Result: partial native convergence established; complete protected renewal not established.

**Integrating the helper into the regenerative tree removes G-213's detached-helper cleanup race without adding agents. It does not make both leaf-restoration branches necessary for release.** Complete exploration finds a 14-interaction premature core entry and a separate 14-interaction premature gate-copy entry. Every maximal execution of this integrated two-packet construction still terminates after 32 interactions with the complete final module restored.

The remaining obstruction is exact: after the other restoration work converges, the native release predicates are `X AND W` for the core and `Y AND Z` for the gate-copy entry. The exact renewal predicate is `X AND Y AND Z AND W`. No acceptance condition was weakened to turn this partial result into a success.

## Contract and scope

The founding kernel is unchanged. The prepared topology may differ from G-213; its own complete functional organization must recur, including every blocking component, every labelled interface port, and required material retirement. A valid boundary partitions the entire net into the renewed module, untouched remaining identical packets, and passive boundary anchors. Subsequent processing must remain possible. Any enabled principal interaction involving any future-packet agent before its exact boundary is a violation, even if that interaction is not selected.

All transitions are unfiltered `Universe.rewrite` calls. There are no live wiring edits, prepared Gamma replacement gates, gate banks, extra scheduling rules, or resource-limit signals. Observations do not influence the execution. Three focused constructions were explored: the integrated helper/tree candidate and the two direct auxiliary couplings that exhaust the alternatives to G-213's separate core/helper loops at that fixed four-port interface. These are not a search over arbitrary interaction nets.

## What the preserved G-213 counterexamples actually lack

Both G-213 13-event prefixes already restore the newborn core and helper auxiliary loops. The missing operations are the complementary pair of gate-leaf attachments and retirement of old helper material. These are different causal defects.

In the original motif, C and H are Gamma auxiliary loops, D.0 meets C.0, and D.1 meets H.0. C–D commutation creates Deltas p/q and Gammas r/s. The core loop makes p–q an active pair. Choosing its Delta annihilation closes both newborn Gamma auxiliary loops. H–r is then a closed, disconnected Gamma pair. The exact native prefix is `(1,6), (29,30)`; the isolated pair is `(2,31)`.

**Empty-boundary cleanup lemma.** If required retiring material R is disconnected from the rest of the net N, a native interaction in N cannot inspect R. A release sequence available after R disappears is also available with R still present, provided host resource guards are inactive. For this Gamma cleanup there are no births, so postponement does not even change fresh-ID allocation. Its cleanup may occur after release. Therefore possible continuation and all-schedule cleanup-before-release cannot both be obtained by downstream rewiring alone while retaining this motif.

The preserved 15-event cleanup-only counterexample completes all G-213 interface restoration but leaves `(2,31)` pending. The exact module map exists and both future entries are enabled, yet exact renewal fails because retiring material remains. This isolates the cleanup defect from the separate leaf-interface defect.

The local reasoning uses standard interaction-net persistence and commutation of disjoint principal pairs, rather than a new synchronization rule. Lafont states the corresponding strong confluence property in section 1.2, Proposition 1. Confluence does not assert protected intermediate readiness. [Primary paper: Interaction Combinators](https://chorasimilarity.wordpress.com/wp-content/uploads/2024/01/ic-lafont-1.pdf)

## Moving helper retirement into the same native computation

The integrated candidate retains **five Gamma module agents, eight Delta agents per packet, and seven external slots**. The module now has a core auxiliary loop C and a four-Gamma helper/gate tree:

```text
H.1--A.0     A.1--L.0     A.2--Q.0
```

H's second auxiliary is an external helper port. The helper is now part of the tree rather than a separate loop; the renewal target explicitly includes that changed topology. No new blocker is added. The module slots are C.0, H.0, H.2, L.1, L.2, Q.1, Q.2.

The identical Delta packet is D/T/R/S/X/Y/Z/W, with internal wires:

```text
D.1--R.1    D.2--T.0    T.1--S.1    T.2--X.1    R.2--Y.1
```

| Role | Input port | Output port |
|---|---|---|
| core | D.0 | W.1 |
| gate root | R.0 | Z.1 |
| helper | S.0 | S.2 |
| left 1 | X.0 | X.2 |
| left 2 | Y.0 | Y.2 |
| right 1 | Z.0 | Z.2 |
| right 2 | W.0 | W.2 |

Outputs connect to the same labelled inputs of the next packet. Species, all indexed internal wires, and all slot assignments are identical across packets. Seven passive Gamma anchors close the last interface and never interact. As in G-213, the packet has three components; all input material is explicit.

Copying H makes its processing copy meet the first processing C copy. Their Gamma annihilation reconnects the A branch to the service path through the S restoration interaction. An A/service annihilation then establishes the processing children's path. The children's Gamma annihilation provides the two leaf splices. Helper retirement has a boundary in this computation and cannot be detached in the old way.

The finite graph confirms the precise improvement: every premature first exposure with the second packet untouched already has the complete newborn internal C plus H/A/L/Q structure, its helper port attached, and all original module agents consumed. The only material still preventing exact renewal is unfinished leaf copying. This is not a claim that the whole seven-port module is already restored.

## The remaining dependency is a product of two paths

There is a reachable state after 12 native interactions with the internal five-Gamma organization restored and all non-leaf work finished. Four independent Delta–Delta leaf-restoration pairs remain enabled. The current-copy channel of each pair participates in continuation; its other channel attaches a distinct leaf port of the retained tree.

The complete graph contains exactly 16 states representing every subset of these four completions, before any second-packet agent is consumed. In this domain:

```text
next core enabled       <=> X and W completed
next gate entry enabled <=> Y and Z completed
exact renewal           <=> X and Y and Z and W completed
```

| Completed leaves | Core enabled | Gate entry enabled | Exact renewal |
|---|---|---|---|
| none, or any one | no | no | no |
| X,Y or X,Z or Y,W or Z,W | no | no | no |
| X,W | yes | no | no |
| Y,Z | no | yes | no |
| X,Y,W or X,Z,W | yes | no | no |
| X,Y,Z or Y,Z,W | no | yes | no |
| X,Y,Z,W | yes | yes | yes |

These rows group all 16 subsets. Six distinct graph states expose input prematurely with the second packet still untouched. All such states in the entire reachable graph lie in this table. At most three completed leaf operations can therefore suffice for premature exposure; two suffice in the shortest examples.

**Fixed-channel obstruction.** The final processing-child Gamma annihilation supplies the matching X.1–W.1 and Y.1–Z.1. Its principal contact does not require completion of all leaf copies. The two paths can finish separately. With each other leaf-copy channel committed to its distinct retained interface wire, simply reconnecting the ends of these two release paths does not make both paths consult all four independent operations. Their missing conjunction must enter the principal dependency that permits release, or the copying/return organization must change. An external order, an extra independent blocker, or a preferred trace does not supply that conjunction.

This is a structural statement about the tested copying and channel organization, not a theorem that binary interactions cannot converge. A principal connection can, in principle, acquire many prerequisites through preceding native interactions. Agent arity alone supplies no general impossibility proof.

## Exhaustive results

All three graphs were fully expanded modulo fresh-agent identifier renaming, preserving every original identity, species, port index, counter, active choice, and edge multiplicity. No fairness assumption or partial-order pruning was used.

| Construction | States | Native edges | Maximal schedules | Events per maximal execution | Result |
|---|---:|---:|---:|---:|---|
| Integrated helper/tree | 1,386 | 5,267 | 5,844,268,013,373,904 | 32 | Final renewal always; protection fails |
| Direct parallel C/H coupling | 232 | 740 | 252,560 | 12 | Quiescent failure; second packet blocked |
| Direct crossed C/H coupling | 232 | 740 | 252,560 | 12 | Quiescent failure; second packet blocked |

Totals: 1,850 states and 6,747 edges. Every edge increments tick and every reachable state was expanded, so these are finite termination results, not depth-bounded sampling. The 50,000-state and 64-event guards were not reached. Peak population is 40 against capacity 256. Fuel remains positive throughout.

For the integrated candidate:

| Execution history | Count |
|---|---:|
| Protected exact renewal followed by second processing | 2,042,087,357,685,760 |
| Exact intermediate boundary eventually reached, but earlier exposure occurred | 1,813,275,459,012,864 |
| Exact intermediate boundary skipped | 1,988,905,196,675,280 |

All rows finish with both packets consumed and the same exact final module, after 32 interactions. The unsafe total is 3,802,180,655,688,144. Schedule counts are discrete rewrite-path counts, not probabilities. Termination and final renewal do not imply inevitable passage through the protected intermediate boundary.

The two direct C/H couplings explain why merely joining the former loops does not solve the problem. Four auxiliary ports have three perfect matchings: the original two loops and two cross-agent alternatives. After C–D commutation followed by H–r Gamma annihilation, the alternatives produce either `p.0--q.1, q.0--p.1` or `p.0--p.1, q.0--q.1`. Their fresh Deltas are permanently inactive.

**Frozen-principal-cycle lemma.** If every principal of a set F is connected to an auxiliary of an agent in F, no first native interaction can consume an agent of F. Outside interactions cannot change those internal principal wires. Hence the cycle persists without external rewiring, regardless of the rest of the schedule. In these controls, persistent Deltas rule out exact five-Gamma renewal. Their safety is failure to continue, not successful protection.

## Counterexamples and resource accounting

For the integrated two-packet graph, module IDs are C/H/A/L/Q = 1/2/3/4/5; packet one D/T/R/S/X/Y/Z/W = 6/7/8/9/10/11/12/13; packet two = 14 through 21; anchors = 22 through 28.

Both shortest counterexamples begin:

```text
(1,6) (2,8) (3,33) (4,37) (5,38) (7,32) (9,34)
```

The core prefix then selects `(10,41), (13,46)`; the gate prefix selects `(11,42), (12,45)`. Both finish with:

```text
(29,30) (31,35) (39,51) (49,50) (43,47)
```

After 14 interactions the core counterexample enables `(14,52)` with Y/Z restoration pending. The gate counterexample enables `(16,36)` with X/W pending. In both cases the full module map is absent, the next packet is untouched, and the original module is gone. No reachable smaller-depth state enables future activity.

Their ledger is **28 + 24 births − 28 consumptions = 24 agents**: the five renewed internal module Gammas, seven anchors, eight future packet Deltas, and four unfinished copying Deltas. At the protected first boundary the ledger is **28 + 24 − 32 = 20**. After both packets it is **28 + 48 − 64 = 12**. Each protected 16-event cycle uses six Gamma–Delta, seven Delta–Delta, and three Gamma–Gamma interactions. All five functional module agents are natively replaced; the next packet is not consumed to prepare that boundary.

## Proof scope and conclusion

The complete finite graphs establish all two-packet path counts, shortest counterexamples, termination, and terminal outcomes. The sixteen-state completion table exhausts the residual first-handoff problem for the integrated candidate. The empty-boundary and frozen-principal-cycle lemmas are local mathematical invariants with the stated assumptions. The two exposed continuation paths also give counterexample prefixes in longer untouched identical-packet tails, because adding such a tail cannot change their local prerequisites.

No all-schedule safe construction was found. Therefore the conditional three-packet success verification and a general induction proving protected recurrence were not triggered. The existing contract remains the criterion. General possibility in the founding mathematics remains open: this result excludes the specific disconnected-cleanup and split-channel organizations, not all native organizations.

The genuine improvement is that retirement can be moved into the same native causal computation without increasing the number of agents. The unresolved step is combining both remaining leaf-completion paths into one necessary predecessor of every input interaction.

## Reproduction and validation

```powershell
python -S g214_probe.py
python -S -m unittest -v test_g214 test_genesis
```

The probe reuses the unchanged G-213 explorer with a scoped substitution of its initial-state constructor. It does not substitute the kernel, scheduler, observations, or live transitions. Six focused tests replay all 6,747 edges with explicit species/port bijections fixing original identities, recalculate path counts independently, verify the completion table and ledgers, and check predecessor artifacts. Eleven existing kernel/archive tests also pass: **17 tests** total.

`g214_graphs.json` retains all reachable native choices, including every counterexample path, with representative reconstruction data. `g214_evidence.json` retains explicit terminal-history witnesses, both entry counterexamples, local obstruction witnesses, the 12-event residual-state witness, and the full completion table. The inherited G-213 counterexamples remain byte-identical. `g214_validation.json` records reproducibility, source hashes, the G-207 manifest check, and G-208 through G-213 artifact checks.

Kernel SHA-256: `67ae1afcbac32ca8d6422c95c331dfda5bba367cda8d6d4cfd2b85b9cec1ace2`.

Integrity exception: the current top-level `README.md` differs from its old G-207 manifest entry. It was not edited or reverted by this experiment. The other 2,941 manifest entries match; all 42 artifact entries recorded by G-208 through G-213 match. Validation records both README hashes and preserves the historical manifest unchanged. This documentation exception does not affect the kernel or the computational evidence.
