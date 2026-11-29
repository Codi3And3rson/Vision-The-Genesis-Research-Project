# Genesis 1.16 — G-116: Intrinsic Schedule Selection and Growth-Path Suppression

## Disposition

All 1,490 inherited G-115 manifest entries verified before adding files. Founding kernel SHA-256: `67ae1afcbac32ca8d6422c95c331dfda5bba367cda8d6d4cfd2b85b9cec1ace2`. The ideal binary relation is considered with sufficient fuel and capacity; canonical topology omits native bookkeeping. This study establishes schedule-conditioned boundedness and finite recovery witnesses, not intrinsic enforcement of a scheduler, universally bounded nontermination, or life. No external peer review.

## 1. Exact local observation and policy synthesis

The twelve certified G-115 phase states (four per connected recurrence family) have 34 active-pair options. Of these, 13 lead to the prescribed next phase topology (including one alternative isomorphic successor), and 21 lead outside their four-state orbit. Every one-step successor has zero permanently passive agents and a mixed directed cycle. All twelve initial phase states have the inherited mixed-flow growth certificate.

Define the radius-r observation of an active pair by BFS from its two endpoints, ordered by indexed port. Record species, internal port-to-port connections with local traversal indices, free ports, and boundary stubs with remote species and remote port index but no external identity. Take the lexicographically smaller of the two orientations. Radius zero includes the two roots and boundary-stub annotations (so it observes the adjacent species and remote port index). The resulting observation is invariant under all ID renamings by construction, confirmed by an explicit reversed-ID test on all 34 options at five radii. It is not a bare induced subgraph: boundary-stub annotations matter.

| Radius | Classes | Conflicting classes | Options in conflicting classes |
|---:|---:|---:|---:|
|0|18|6|18|
|1|19|6|18|
|2|19|6|18|
|3|21|6|16|
|4|30|0|0|
|5|32|0|0|
|6|32|0|0|
|7|32|0|0|

A conflict means the same observation appears with both next-phase and off-phase successors. A sound observation-only allowlist must exclude conflicting classes. At radii zero through three only six of the twelve phases have any unambiguously positive option; therefore no context-free allowlist based on this observation alone can enable all phases while excluding every off-phase edge in this catalogue. This does not exclude history-dependent, different observations, or alternative recurrent cycles.

Radius four suffices: 12 positive observation classes. At each phase every enabled option leads to the intended next phase, via exact port-preserving correspondence. Thus induction proves continued activity, zero shedding, population <=16 and periodic topology under any enabled choice, with sufficient execution resources. Run a uniform random tie selection with seeds 116000+i, 1,024 steps per family: 3,072 native steps, 768 four-step periods, 3,328 independently executed enabled-option checks. Peak 16 in each. Exhaustively visit all allowlist choices for four steps starting at each of twelve phases: 58 edge traversals and 16 complete paths. Each returns to the starting topology and consumes every pair present at that starting boundary. Repetition implies bounded waiting for persistent active pairs under the allowlist.

Leave-one-family-out test of the radius-four observation lookup: all 34 held-out options unknown (12,11,11 by family). No claim of learned generalization. Policy is a catalogue-fitted external observer, not embedded in agents or kernel. Radius four can cover much of a 14-16 agent graph and is not a guarantee of scalability or physical decentralization.

## 2. Scheduling perturbation recovery

For every one of 21 off-phase choices, begin at its actual native successor and search for a return to any phase of that same four-state orbit. BFS excludes passive shedding, free-port changes, populations >22, depth >8, and uses an expansion budget of 500. All 21 return: ten in one additional interaction, six in two, five in three. Because BFS examines all shorter admissible paths, these are shortest within this search window. There were 388 native option trials, 269 discovered-state incidences and 37 native recovery-path replay steps. All perturbed initial populations <=18. Every returned endpoint matches a certified phase canonically, which suffices for exact port-indexed isomorphism under the inherited canonicalization. The native paths are stored. No assertion of spontaneous recovery, arbitrary repeated disturbances, or repair of damage to wires or agents.

## 3. Complete population-window closure

From each G-115 period start, explore all native transitions with zero passive population, unchanged free ports and population <=16. Every native option is either recorded with an exact topology representative or with an explicit exit reason; independent tests check every arc and exit. All three finite-window closures finish under the 3,000 expansion budget. All observed exclusions are population exits, not shedding or free-port loss.

| Family (zero-based) | States | Options | Retained edges | Population exits | Initial SCC | Internal SCC edges | SCC exits | Max shortest return distance |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|0|138|456|362|94|136|360|92|21|
|1|33|97|87|10|33|87|10|14|
|2|68|194|172|22|68|172|22|18|
|Total|239|747|621|126|237|619|124|—|

The 239 topologies are mutually distinct across these three closures (checked by canonical keys); 237 belong to the respective initial strongly connected components. Within these SCCs each state can reach the initial topology by a native route without exceeding 16 agents. The shortest-return distances provide a constructive external feedback certificate: away from the reference state select an internal edge that reduces distance by exactly one; at reference choose an outgoing internal edge. Such a policy is total in the initial SCC and returns repeatedly, provided no further disturbance. Distance bounds are 21,14,18 from any SCC state. This is a graph-based controller, not a local self-organizing mechanism. Exits are allowed by the founding laws. A complete window is not an unrestricted quotient; every one of the 239 window states has a mixed-flow cycle, so arbitrary schedules remain unbounded in the ideal resource model. The 239-state flow-cycle observation was independently calculated, not recorded as a separate table in the JSON; it can be reproduced by applying mixed_cycle to every stored state.

## 4. Untrained annihilation-first scheduling

Define a simple policy independent of catalogue, IDs and global topology: if any same-species active pair exists, enable all same-species pairs; otherwise enable all mixed pairs. All ties explored, canonical state merging; no external clock or learned signatures. Start from each G-115 recurrence start. Cap 64, expansion limit 1000; stop and report any witnessed exit. Family 0: a native 26-step prefix reaches population 66; 148 expanded, 225 tried options, 154 discovered. The test is a concrete counterexample to population <=64 for that policy, not proof of an infinite growth trajectory restricted to the policy. Family 1: 9 states, 11 arcs, 5 SCCs, 1 cyclic SCC; family 2: 10 states, 12 arcs, 5 SCCs, 1 cyclic SCC. Both closures have no exits and all states remain active, no passive material; peak 14. These two closures certify bounded nontermination under every tie choice of the externally imposed policy by induction on complete finite reachability. They do not establish fairness for this policy (separate allowlist fairness above), or native suppression of prohibited mixed steps. The founding kernel permits all active pairs, regardless of scheduler preference. No modifications are made. During development an initial exact-metadata replay assertion failed because inherited clone resets fuel; corrected by checking agents, wires, tick and next_id, with the replay terminal retaining actual fuel. Final tests pass.

## 5. Structural growth-suppression screen

From the three original 14-agent period starts, enumerate two alternative pairings of every pair of auxiliary-to-auxiliary wires and every gamma/delta species swap. These are observer-side edits of initial conditions only, preserving indexed port validity, closed boundary, agent count, species counts, and initially active dependency forest. Deduplicate canonically across the original 12 phases and all mutations; require connectedness. 331 raw variants, one duplicate/original, one disconnected, 329 connected unique (215 auxiliary switches,114 species swaps). Of these, 260 have immediate mixed-flow growth; the inherited path observer (128 steps, core population bound 128) certifies 326 flow-growth and 3 terminal, no unknown cases. Replay all 251 native classification-prefix steps in the full graph with passive projection accounting; extend each growth witness eight native steps (2,608 total, +16 agents each). The three normalizing paths are termination certificates by inherited binary strong-diamond random descent. None of these mutations is an example of universal bounded nontermination. This is exhaustive only for the two defined edit types at the three starts, not arbitrary initial-condition edits. The structural-mutation screen is not a recovery test for the unedited orbit.

## 6. Tests and reproducibility

Ten tests passed: seven G-116 reproduction/independent checks plus G-115 founding-kernel and two inherited regressions. See `g116_tests.txt`. All work is local in the research environment. No user execution required. The prior archive is preserved byte-for-byte inside the new package as individual inherited files (not a nested ZIP). New scripts do not modify them. For actual run commands see README_G116.md. The chosen search budgets, radius observation, fitting rule, policy, edits and next objective are investigator decisions, not user-specified constraints.

## 7. Next objective — G-117: Native Interaction Gating and Intrinsic Regulation

Use the two fully closed annihilation-first policy graphs as positive controls, and the third family's population exit as a negative control. Seek port-graph structures that encode causal prerequisites for the currently prohibited mixed interactions, rather than imposing a scheduler or changing rewrite laws. Explore the relation between zero-loss SCCs and growth cycles, and synthesize gate-bearing candidates using only existing agents. Require native topology recurrence, zero permanent accumulation, all alternative native options audited, unrestricted weighted-quotient closure, and nontermination under all allowed native schedules before claiming intrinsic boundedness. Keep external policy and mathematical native guarantees distinct; investigate fairness as a separate requirement.
