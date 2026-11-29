# Genesis 1.56 — G-156: Productive Event Synthesis and Outgoing Birth-Lineage Closure

## Result and scope

G-156 is a negative productive-synthesis result and a positive mathematical constraint result. No connected binary constructor P satisfying P →* P ⊔ D for a certified independently renewing D was found. The founding kernel is unchanged. All calculations concern the abstract native graph rewrite system with sufficient host fuel and capacity. No new native rule, scheduler constraint, or external graph rewiring during an executed trace is introduced.

## Outgoing birth-lineage closure

Mixed gamma–delta creation makes two delta and two gamma agents. Their auxiliary ports form the fixed indexed K2,2 pattern (see genesis_kernel.py). An auxiliary-to-auxiliary birth edge between two surviving agents cannot change unless at least one endpoint agent is consumed: every native rewrite is local to its consumed pair and its incident strands. Therefore if x is an outgoing daughter survivor, each opposite-species sibling y from its birth quartet either survives in the same daughter or is consumed during the trace. It cannot survive in the returning parent because that would leave a cross-component edge.

If y undergoes a later mixed interaction, the connection to x's auxiliary port is transported to a newborn principal of the species opposite y. This new principal cannot be part of an active principal-to-principal pair while x survives. Its wire persists, so the newborn must survive in the same daughter. This is principal trapping. In particular the final daughter must contain the relevant same-species auxiliary-to-principal edge and the trapped child must occupy the corresponding output birth slot. Otherwise the non-daughter sibling y must undergo same-species annihilation, not mixed creation.

This applies irrespective of the order of unrelated rewrites. The proof assumes a binary-only emission trace, that the specified daughter endpoint agents survive to the final boundary, and that daughter and returning parent are disconnected there. It does not say that these daughter agents never turn over after the emission boundary.

## Exact partition-based lower bounds

For an all-born daughter, partition its agents by their actual mixed birth quartets. Every nonempty group must inject into four fixed indexed birth slots with matching species. Every co-surviving cross-species sibling edge must be present in the target graph with its exact port indices. These requirements are necessary even when other newborns are consumed. Enumerate every such injection. For each group calculate the number of non-output gamma and delta siblings forced to be annihilated by the principal-trapping condition. Count each non-output sibling only once in its quartet.

For a returning constructor and a daughter containing g gamma and d delta agents, species accounting gives g=M−2A_gamma and d=M−2A_delta, where M is mixed creation count and A_s is same-species annihilation count. Thus mandatory annihilation slots F_gamma and F_delta require M≥g+F_gamma and M≥d+F_delta. The number of daughter-bearing quartets cannot exceed M. Parity and at least one annihilation (mixed creation alone cannot disconnect a connected binary component) also apply. Minimize 2M−(g+d)/2 over the admissible partition vectors. This is an exact solution of a relaxed necessary-constraint problem, not a complete reachability lower bound search: actual legal traces may require more events or not exist at all.

| Target minimum state | Gamma | Delta | Min. daughter-bearing groups | Min. M | Min. native events |
|---|---:|---:|---:|---:|---:|
| Original | 8 | 6 | 7 | 14 | 21 |
| 72 | 8 | 6 | 7 | 14 | 21 |
| 264 | 8 | 4 | 6 | 12 | 18 |
| 278 | 10 | 4 | 7 | 14 | 21 |
| 371 | 8 | 6 | 7 | 14 | 21 |

Two independent algorithms agree: Pareto-pruned partition dynamic programming (g156_lineage.py) and a capacity-feasibility bitmask recursion using independently extracted native birth geometry (g156_bounds_verify.py). The selected Pareto vectors (number of groups, forced gamma slots, forced delta slots) are respectively (7,5,6), (7,5,6), (6,3,6), (7,3,6), (7,6,7). They are feasible in the relaxed partition model, not actual productive witnesses.

## Event skeleton synthesis

A finite periodic lifetime template specifies event types, birth slots, consuming slots, additional period residence, and parent boundary correspondence. Outgoing slots are never consumed during the period. All parent agents in the tested synthesis family descend from recurring birth slots; persistent external scaffolds and outgoing initial agents are not represented. The base synthesis templates use a closed parent and earliest strictly later FIFO consumption, with explicit extra residence in the delay sweep.

A partial matching denotes known initial wires; missing wires are unknown, not asserted free. For each proposed event, a known incorrect principal partner excludes the skeleton. The partial relation transports through fixed birth edges, mixed boundary transfers and annihilation splices. Each resulting strand with two surviving endpoints forces an exact wire. Adding information cannot invalidate a previously forced surviving wire: all internal strand vertices have degree at most two and a completed two-ended strand cannot acquire another endpoint. Transfer is therefore monotone under inclusion of consistent partial matchings. At the period boundary, known parent-to-daughter wires contradict the required separation, and a known incorrect daughter wire contradicts the prescribed daughter topology. Pull surviving parent wires back through the specified boundary bijection. Iterate from the empty partial relation. Every true periodic solution contains the iterated partial relation by induction; a contradiction excludes every initial wiring satisfying that exact lifetime skeleton. An incomplete fixed point does not decide existence. A complete fixed point is replayed through actual native rules; the endpoint bijection and separation must be checked. Missing required principal connections in a fully specified closed matching also reject the candidate. This filter is not a universal decision procedure for arbitrary Genesis graphs.

## Search accounting

| Batch | Proposed incidences | Rejected by admission | Tested by strand filter | Positive emitters |
|---|---:|---:|---:|---:|
| Five prescribed daughters | 6000 | 0 | 6000 | 0 |
| Smaller output-agnostic skeletons | 69728 | 0 | 69728 | 0 |
| Three-event extra residence variants | 12096 | 0 | 12096 | 0 |
| Sibling-closure directed, prescribed daughters | 30000 | 12734 | 17266 | 0 |
| Sibling-closure directed, small outputs | 30000 | 17320 | 12680 | 0 |
| Principal-trapping directed, prescribed daughters | 36000 | 17379 | 18621 | 0 |
| Total | 183824 | 47433 | 136391 | 0 |

724620 partial strand transfers were performed across these batches. These are symbolic structural calculations, not native rewrite counts. Proposals are incidences, not deduplicated topologies. The 6000 individually retained prescribed-target skeletons all contradict known wiring; an independent endpoint-chasing implementation verifies all 6000 rejection decisions (105 classify the same terminal contradiction as daughter mismatch instead of a cross-wire mismatch or vice versa). The 69728 smaller templates include exhaustive enumeration of 1728 M=2, one-annihilation, two same-species outgoing-agent templates with earliest FIFO consumption, both species and every event order, with labeled consumption permutations. The other 68000 are seeded samples. The 12096 delay variants add one extra period to each of six individual consuming slots separately, or to all six together, for those 1728 templates; arbitrary delays, scaffolds and output initial-agent transfer remain untested. All tested templates were contradicted, not merely timed out. No universal impossibility claim follows.

Sibling-closure admission assigns mandatory non-output opposite siblings to consumption strictly after their birth. The nested time eligibility sets permit exact latest-release-first assignment for the specified output allocation. Principal-trapping directed admission instead uses augmenting-path matching to assign mandatory slots only to later annihilations or to mixed events whose output child slots match the exact daughter topology. All admitted cases in these bounded seeded sweeps still fail downstream structural constraints.

## Verification and positive controls

- Extracted exact lifetime skeletons from 142 inherited connected recurrent witnesses, including up to five period residence. 130 are fully wired; 12 are open. The unpinned partial reconstruction recovered 122 complete native returning controls and retained a compatible partial fixed point in 20 cases. All 130 fully wired pinned controls replayed natively. These controls are not emitters: daughter_count=0.
- 6480 native recurrent and 612 native fission transitions agree with the strand projection. 21276 arbitrary-subset checks and 1090162 forced-wire comparisons verify that partial known wires are consistent with the native full result. These empirical checks complement the monotonicity proof.
- Replayed 7812 interactions in 15 prior complete all-born constructions and 45 reordered construction trials. At the final boundaries, 120 all-born components were audited, with 1616 daughter-bearing groups, 2549 mandatory sibling consumptions (1595 annihilations, 954 mixed transfers), and 1486 persistent principal-trap observations. The native audit independently checks actual birth IDs, actual consuming event and exact final connections. These are prior prepared-fission controls, not new emitters.
- Inherited regression: 189/189. New tests: 6/6. Total 195/195.

## Limits and decisions

The construction-length bounds require an all-born daughter of the specified minimum-state topology and a binary-only returning parent. Daughters carrying older initial agents, persistent scaffolds, other output phases and arbitrary lifetime delays remain open. All synthesis inputs, target topologies, schedules, output slot assignments, random seeds and batch sizes were selected by the researcher. The search is not exhaustive beyond the stated finite template class. One reference-control extraction initially omitted agents resident across multiple periods; mapping propagation through the known boundary bijection corrected this. The independent rejection audit originally demanded identical labels for two overlapping terminal contradiction types; it was corrected to compare rejection decisions while retaining the 105 label-order differences. Inherited tests emit nonfatal unclosed-file ResourceWarnings. External peer review remains outstanding.

## Next objective G-157 — Inverse Daughter-Port Synthesis and Annihilation-Pair Closure

Start from the exact output topology of reduced core 264. Construct backward from its outgoing auxiliary wires and mandatory sibling annihilation pairings, rather than assigning all consumption slots at random. Impose exact port-splice equalities, principal activation order, and the returning parent's boundary matching simultaneously. Investigate whether transferred older parent agents or persistent scaffold slots remove the observed all-born construction bottleneck. Only certify a productive witness after direct native replay, exact parent return, independent daughter recurrence, and repeated emission without prepared inventories. Retain the distinction between local regulation and global expansion.
