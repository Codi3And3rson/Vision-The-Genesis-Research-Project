# Genesis 1.74 — G-174
## Joint Causal Deficit and Productive Parent Design

### Scope and inherited evidence

G-173 was extracted and its 2,463-file manifest checked. The founding kernel is not modified. This objective investigates why the selected finite native construction quotas cannot achieve exact parent-plus-daughter topology, and whether the identified obstructions can guide candidate selection. It does not establish an autonomous reproducer, or a universal impossibility theorem. All exact claims about causal quotas are conditional on the inherited complete finite causal-universe construction and its signature-term representation. The daughter population bounds are inherited certificates, not newly established here.

### 1. Unit-minimal incompatible demands

Represent a structural lower demand by a nonnegative integer vector d indexed by wire and agent-star signatures. A demand is feasible when there is a native causal ideal within the selected rule quota box whose signature multiplicities dominate d. Feasibility is downward closed in d. An incompatible demand vector c is unit-minimal when c is infeasible and c minus any single positive-coordinate unit is feasible. Consequently every strictly smaller nonnegative vector is feasible. This does not imply that c has minimum cardinality among all incompatible vectors.

For each of the 73 inherited cases with a completed compatibility exclusion, choose a negative query with the largest number of signatures (then total demand). Repeatedly decrement a coordinate when a completed query still excludes the relaxed vector. Stop at a fixed point and separately verify every one-unit relaxation. A capped query is not a negative proof. Revisit prior capped reductions after other coordinates change. Replay a native witness for each feasible final relaxation.

Results: 73 unit-minimal certificates; 207 feasible one-unit relaxations; 1,687 intermediate reduction queries, one of which capped. All final minimality decisions completed. The selected original certificates contain 1,771 required incidences; the reduced certificates contain 494. Distinct signatures per core: 6 single-signature, 26 two-signature, 20 three-signature, 16 four-signature, 5 five-signature. These are incidence demands, not distinct physical components. Stored in g174_cores.json.

### 2. Conflict-directed minimum deficit

Define the deficit of a lower-demand vector d at quota q as

    Delta_q(d) = min over feasible ideals I of sum_s max(0, d_s - T_s(I)).

Equivalently this is the minimum number of unit decrements needed to reach a feasible vector. This equivalence follows because for each ideal the largest feasible vector below d realized by that ideal is the coordinatewise minimum of d and its actual signature counts.

The solver maintains a best-first queue of demand vectors ordered by total decrements from d. For an infeasible vector v, obtain any proved incompatible subvector c <= v. Every feasible vector w <= v must violate at least one positive demand in c, i.e. some w_s <= c_s - 1. Branch by lowering the corresponding coordinate of v to c_s - 1. These children cover all feasible subvectors of v, so with duplicate elimination and nondecreasing cost ordering, the first reachable vector is optimal. A capped main query terminates with the current lower bound rather than an asserted optimum. The core minimizer can be capped without invalidating this branching argument, provided the returned core is still proved excluded.

For two selected original cases per family (12 cases total), compute the exact deficit of the selected original certificate, not the deficit of the whole endpoint signature inventory. All 12 complete. Minimum deficits: 2 (3 cases), 3 (5), 4 (4). Main frontier queries: 198, excluding nested minimization queries. Each feasible witness is replayed. Six inherited small audit examples are also compared against enumeration of all causal ideals followed by native signature measurement in the targeted test suite. Stored in g174_deficit.json.

### 3. Quota relief

For two unit-minimal redesign cores per family, rebuild the causal universe at each K=5,6,7, stopping at the first feasible result. Do not merely relax quotas on the smaller old universe. Of 12 tested cores, three become feasible (one each at K=5,6,7); nine remain incompatible through K=7. There are 30 completed negative queries and three native positive witnesses. Feasibility concerns the selected core demands only and is not an exact repair ledger or full topology witness. Stored in g174_relief.json.

### 4. Core-guided redesign

For each of the six inherited parent families, select a native prefix with a large unit-minimal core. Generate connected native descendants of these prefixes by seeded random legal schedules of lengths selected from 1,2,3,4,5,6,8,10, rejecting inherited or previously selected canonical duplicates and any disconnected intermediate state. Seed 174. Retain eight distinct candidates per family. All 48 are native reachable; 51 attempts were made. Build each target as the candidate itself plus reduced-264 phase 31. Evaluate the previous core's signatures using the new target's actual multiplicities at quota K=4. Rank by feasibility, missing raw term multiplicities, total projected demand, schedule length and attempt index. This is an explicitly heuristic screen, not a proof of optimal design or exact preservation of the original core. All 48 retain at least one demand in the projected core.

27 of 48 pass the projected core; all 12 top-ranked (two per family) pass. In comparison four of the six first chronological candidates pass; include the first candidate in each family in full endpoint testing when not already selected. The comparison is small, nonrandomized and overlaps the selected pool. A total of 15 distinct selected endpoint searches complete negatively (89 solver nodes). Passing a local demand set is insufficient to achieve full endpoint signatures and exact isomorphism. The other 33 candidate endpoints were not tested; their status is unresolved. Stored in g174_design.json.

### 5. Alternative recurrent daughter configurations

Two previously pending reduced-264 phases (25 and 29) and the inherited G-136 minimal states of parent, 72, 278 and 371 are tested. These are existing independently recurrent organizations or phases, not newly discovered organisms. Seed 17402 for random native continuation. Each remains connected throughout 128 native events, within its inherited population bounds, and all original agents are consumed by the final event. Observed ranges: phase 25: 14..36; phase 29: 14..34; parent: 14..44; 72: 14..38; 278: 14..42; 371: 14..36. Total continuation events 768. For each daughter and each of the six parent families choose the inherited redesign prefix with the smallest selected minimal core; solve exact parent-plus-daughter topology at K=4. All 36 cases complete negatively (504 solver nodes). Stored in g174_daughters.json.

### 6. Conclusions and limitations

The new methods isolate exact finite lower-demand obstructions and quantify how far selected signature demand collections are from simultaneous feasibility. They also enable targeted native candidate screening. The 51 full endpoint tests in this objective closed negatively. No exact parent restoration or second emission is demonstrated. Minimal cores, deficit measurements, relief and candidate screens do not establish permanent impossibility. Higher quota regions, other endpoint phases, other native parents and the untested redesign endpoints remain open. Researchers selected the seeds, caps, rankings, quotas, inherited candidate families and selected daughter states. An intermediate core minimization implementation was corrected to revisit capped reductions; all published core minimality certificates completed. The full historical regression suite has not been run in this objective. Independent mathematical review remains outstanding.

### 7. Next objective — G-175

Iterative Conflict-Guided Constructor Synthesis: extract new conflicts from the redesigned candidates that pass their original cores; retain a growing set of incompatible structural requirements and use joint-deficit ranking rather than a single projected core; compare guided search with fixed-seed unguided baselines; test the unexamined redesign candidates and additional daughter phases where appropriate. Acceptance still requires exact parent-plus-daughter native topology, independent daughter continuation, and two consecutive emissions. Avoid claiming progress in reproduction merely from improved signature compatibility.
