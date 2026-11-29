# Genesis G-095 — Native bounded homeostasis and reversible useful work

## Outcome

No universally bounded recurrent structure or renewable nontrivial register update was established. A sufficient structural condition for unbounded population growth was proved and verified under the unchanged native kernel. G-093 remains the finite resource-funded feedback baseline; G-094 remains a selected-schedule recycling demonstration, not homeostasis.

## Directed-cycle growth theorem

Consider mixed active pairs A=(gamma_A,delta_A). Define an arc A->B when gamma_A auxiliary i is wired to delta_B auxiliary j. Take a simple directed cycle of k distinct active pairs (including k=1). Commute each of those original pairs once. Distinct active pairs are disjoint and their principal bonds survive the other selected commutations. The arc from A to B then connects the principal of delta child i of A to the principal of gamma child j of B. These form k new mixed active pairs. The internal commutation-grid wire between gamma child j of B and delta child i_B of B links the new pairs in the same directed cyclic order. Their port indices are tracked explicitly in `g095_cycle_growth.round_step`. Thus the cycle repeats, increasing population by 2k per round, or two per commutation. By induction, for every finite proposed bound there exists a legal finite native prefix exceeding it, given adequate fuel and capacity. No fairness claim about an infinite commutation-only schedule is needed for this finite-prefix result. This is sufficient, not necessary, for unbounded reachable population. Absence of the motif is not a boundedness certificate.

## Evidence

190 recurrence records (49 inherited general, 3 scaffold, 138 new) were screened. The single-pair motif occurs immediately in 106 records (80 deduplicated). The generalized cycle occurs immediately in 121 records (91 deduplicated): 106 length-one and 15 length-two. All three G-094 scaffold records are covered. Each positive directed-cycle witness was replayed for 64 rounds; 8,704 growth commutations total. The 69 other records have no detected cycle in the tested 64-step mixed-only walk; their status is unresolved. A further synthetic test covers all 4, 16 and 64 port orientations of cycles of lengths 1, 2 and 3, and 16 seeded orientations each of lengths 4 and 8 (116 cases), for three rounds each.

## New connected-network search

Seeded random generation with a designated mixed active pair, gamma/delta/epsilon symbols and possible free ports. Retain unique connected indexed topologies; use cleanup-first execution for up to 32 rewrites, screening population above 24. The sample is not exhaustive.

| Initial agents | Unique | Quiescent | Overflow | Recurrent | Step bound | Distinct recurrence entries audited |
|---:|---:|---:|---:|---:|---:|---:|
|4|1032|498|471|58|5|40|
|6|1657|862|633|126|36|81|
|8|348|205|120|17|6|17|
|Total|3037|1565|1224|201|47|138|

All 138 retained recurrence entries have a native overflow witness above 24 agents under breadth-first exploration with a node bound of 800. The exploration terminates on a counterexample and is not complete reachability enumeration for these cases. Overflow of a fixed bound alone does not prove unboundedness. The directed-cycle theorem covers 87 new records; the other 51 remain unresolved for all possible bounds.

## Register transport

Attach persistent labelled scaffold agents at one or two wire cuts of the 49 inherited recurrence entries; replay known recurrence sequences with explicit native birth-ID translation. Of 2,610 layouts, 759 disconnected, 32 duplicate, 1,819 tested: 1,526 traces interrupted, 288 failed return, five returned with all register anchor identities fixed. No nontrivial register return found. Then independently explore anchor-labelled reachable graphs for the five fixed returns and three inherited scaffold witnesses within population bound 16 (overflow transitions counted, not silently ignored). Each case has 32 states, 44 in-bound transitions and 52 overflow choices; zero register updates according to the stated criterion (unlabelled topology restored but anchor-labelled topology differs). This tests that particular register transport definition, not all useful computation. All eight bounded explorations closed.

## Reproducibility and limitations

`python -m unittest -v test_g095` passes nine tests. The suite reproduces all sampled topology counts, replays all 138 recurrence and overflow witnesses, repeats stratified breadth-first audits, replays all 190 directed-cycle records, checks 116 synthetic orientations, reproduces all 2,610 register layouts and eight labelled graphs, checks the kernel hash, and repeats selected G-093 (1,4,16) and G-086 (4,16) baselines. The complete original random screening walks were not all repeated. Earlier attachment replay required corrected native birth-ID mappings, incorporated into the final implementation. Fixed finite capacity and fuel are experimental limits; the proof is about arbitrarily large finite legal prefixes when those limits are increased. Neither an autonomous regulator nor useful work has been demonstrated. No claim of life or intelligence is made.

## Next objective G-096 — Growth-cycle exclusion and bounded productive recurrence

Use the directed-cycle theorem as a negative certificate, not a new scheduler rule. Search for native topologies whose entire reachable quotient is finite, closed under every enabled rewrite, non-quiescent, and recurrent. Check for overflow with one extra native step rather than simply blocking it. Seek a distinct observable state change or reusable register operation inside a certified recurrent component, and keep finite resource-funded feedback as a separate positive control. If no positive witness is found, characterize the necessary native constraints and report bounded failures. Do not interpret mere periodicity as independent metabolism.
