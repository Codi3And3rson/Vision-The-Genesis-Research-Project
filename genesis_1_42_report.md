# Genesis 1.42 — G-142
## Native motif acquisition and phase-robust identity transmission

**Finding:** The G-141 four-agent local signature is not an identity-invariant acquisition rule. A present-only search and a native counterexample show that the same parent, the same ordered local signature, and the same relay/resource wiring can produce two different persistent daughter outcomes. A fresh reordered frontier nevertheless provided another valid native readout. Autonomous attachment and inheritance remain unresolved.

### 1. Method and preregistered geometry

The unchanged G-141 signature (four distinct ordered stars, each with principal connected to delta auxiliary 1, twelve distinct external neighbors) was sorted lexicographically by species/port tuples, not by agent IDs. `acquire(u)` receives only a present graph. It enumerates all four-delta choices meeting the stated conditions. It does not inspect a trace, parent ID, or future event. A separate observer labels each candidate after acquisition: `mixed` if any selected agent is consumed by a mixed event; `outside` if all are consumed by delta annihilation but at least one partner is outside the selected quartet; otherwise one of the three pairings `0123`, `0213`, `0312`. An extended recurrence is used if needed to consume all initial agents. This is an observer-driven *attachment selection experiment*, not a native attachment algorithm.

Discovery frontiers consist of 144 core reference rotations and 2,672 rotations of the 40 G-140 reordered certificates. Some are related phases of the same orbit. Freeze discovery rule candidates before generating 160 new randomly reordered frontiers (32 per core). A separate deeper-signature experiment repeats the 2,672 older rotations and generates 200 fresh frontiers (40 per core, new seed and lengths). Core reference rotations have no eligible quartet. The old training data are counted once in combined totals. The random frontiers are legal reachable states, not independent statistical samples of all reachable topologies.

| Split | Frontier incidences | Candidates | Closed future pairing |
|---|---:|---:|---:|
| Discovery | 2816 | 309 | 13 |
| First holdout | 160 | 26 | 0 |
| Second holdout | 200 | 90 | 1 |
| Combined | 3176 | 425 | 14 |

The narrower inherited G-141 signature occurred 232 times in discovery, with 5 closed matchings, 138 mixed and 89 outside. It occurred 12 times in the first holdout (10 mixed, 2 outside) and 56 times in the second (9 mixed, 46 outside, 1 closed matching). Thus only 1 of 68 fresh fixed-signature candidate incidences had the required closed matching. These are observed incidences, not probabilities of all possible executions. No pure cross-parent radius-one discrimination rule was found in discovery. No candidate exists at any of the 144 ordinary reference cuts; this geometry depends on reordered frontiers.

### 2. Native counterexample

The initial root is physically constructed by `blind_root(parent, aa, choice, assignment)`, which reads only the present graph and selected quartet, never their future partners. This is deliberately distinct from the subsequent verifier which constructs a successful reference trace using known event identities. The G-141 selector resource is design 264. Every relay is delta. With the common assignment `(0,2,1,3)` the `0123` pairing maps to the parallel resource pairing and `0312` maps to the crossed pairing. Three retained cases were replayed exactly:

| Parent | Source | Matching | Daughter product maximum | Prepared root upper bound | Construction steps |
|---|---|---|---:|---:|---:|
| 72 | old 5, phase 80 | 0312 | 112 | 266 | 24 |
| 72 | old 6, phase 64 | 0123 | 128 | 240 | 21 |
| 371 | old 4, phase 38 | 0312 | 112 | 264 | 16 |

All three share the same ordered local star signature, fixed assignment and resource signature. Each restores the original parent recurrence and yields the inherited independently bounded daughter product. The two parent-72 cases are a counterexample to the proposition that the local readout defines a persistent parental identity bit. The latter parent-72 and parent-371 placements are inherited from G-141 (with canonical order); the first parent-72 placement is new. Another genuinely fresh parent-72 frontier (second holdout trial 20) passes a different fixed assignment `(0,2,3,1)` and yields 128 with a root bound 246 after 28 construction rewrites. The corresponding old positive was also replayed with that assignment. In total five positive replay incidences, four distinct physical parental placements (one repeated with a different assignment). All 18 delayed/reordered tests completed, with 3,840 subsequent exact event-identity comparisons. Root bounds use inherited finite-prefix transfer, not exact root maxima.

### 3. Deeper structural context

The ordered four-root joint port neighborhood is serialized by a deterministic breadth-first traversal. Each next node receives its index according to root order and indexed-port traversal. Species, port numbers and equality of endpoints are recorded; there is no raw allocation ID in the fingerprint. The depth limit stops expansion at the chosen radius. SHA-256 hashes are used as representation keys (collision resistance assumed); the underlying serialization is deterministic. Four radii are examined. A discovery-only rule is deemed pure if each of two parents shows only one closed pairing for the same signature and those pairings differ. None qualifies at any radius.

| Radius | Discovery signatures | Cross-parent discovery signatures | Ambiguous parent/signature pairs | Pure valid parent/signature pairs |
|---|---:|---:|---:|---:|
| 1 | 13 | 3 | 9 | 0 |
| 2 | 231 | 0 | 0 | 12 |
| 3 | 292 | 0 | 0 | 13 |
| 4 | 309 | 0 | 0 | 13 |

An independent predictive audit ignores parent ID: for each radius, freeze all training outcomes by signature and predict only when there is exactly one observed training outcome. In the 90 second-holdout candidates, radius one has 88 seen signatures, only 3 unambiguous predictions (all rejection categories, all correct). Radii 2–4 have zero matching discovery signatures. No positive readout is predicted by any radius. Deeper signatures distinguish the observed contexts but do not generalize here. This is a finite sample result, not an impossibility theorem for local recognition. Recheck of 279 acquisition candidate incidences after random relabeling, and 232 fixed-signature outcome labels, passes; four-depth hashes are relabel invariant for all checked fixed candidates.

### 4. Blind physical attachment failure modes

Representative cases were selected after outcome labeling to cover distinct parent/outcome/split combinations; the blind root wiring itself has no future input. This is a diagnostic stratified sample, not an unbiased estimate of failure rates. The two different fixed assignments produce 22 native trial incidences including five positives and 17 other cases (some physical placements repeat). The inherited classifier and an independent native replay yield six mixed-cycle growth certificates (each replayed eight mixed interactions for +16 agents, with a mixed cycle still present), eight exact alternative periodic replays (classified bounded by inherited causal SCC test, with passive agents; no independent identity-preservation or extrema certificate was made for them here), two non-SCC recurrent returns, one population-limit case. The latter three are unresolved for boundedness. Only the five intended positive constructions certify parent preservation and daughter outputs. No claim of universal safety is made for blind attachment.

### 5. Acquisition obstruction and design consequence

Component locality: a rewrite consumes an active pair in a single connected component. Every replacement wire attaches only to surviving endpoints formerly incident to that pair or to newborn agents. Thus all newborn agents and surviving endpoints remain inside the component's descendant set; no wire to another initially disconnected component can appear. Induction proves that disconnected resource and parent components cannot establish native contact. This holds for all six kernel rules. Free-port persistence: a port of a surviving agent that was free cannot appear among the old boundary endpoints used in a rewrite, so remains free. Therefore an already-existing free port cannot itself be connected to a newly arriving independently disconnected probe. These statements concern native rewrites, not host-side `connect` operations. 2,560 random native locality rewrites and 17,900 surviving free-port checks verify the two invariants on the five tested parent/resource combinations. The proof is structural, not inferred from samples.

A safe next architecture must carry a connected interface from the beginning; its moving or growing signal apparatus must be part of the native causal structure. The current relays are only known to be transparent along selected same-species annihilation events with appropriately paired taps. A mixed consumption transfers the auxiliary endpoint to a new principal rather than performing the designated annihilation splice; an outside annihilation has no paired tap on the consuming partner. Neither permits the intended immediate two-relay restoration argument. The counterexamples show that a local star pattern alone does not certify this precondition. Do not try to solve autonomy by just attaching more externally selected taps.

### 6. Limits and integrity

All inherited files and the founding kernel are unchanged. Search restriction: only distinct-star quartets with twelve distinct external neighbors and delta auxiliary-1 principal neighbors, not all possible port-graph interfaces. Discovery is retrospective (G-141 signature is inherited). The deeper experiment uses another holdout but the candidate geometry is unchanged. Physical experiments use outcome-stratified representatives and not all 425 candidates. No native self-acquisition, arbitrary-phase recognition, parent-dependent inheritance, or reproduction is established. External review remains outstanding. An initial independent locality test iterated dictionary keys instead of items; corrected and rerun. The first exploratory scan was optimized to skip recurrence expansion at empty candidate frontiers. Both changes were confined to new code.

### 7. G-143 proposed objective — Preconnected transparent relay and guarded native acquisition

Seek a relay architecture that stays coupled to the parent through native evolution, with a fail-closed or demonstrably transparent behavior for mixed consumption and outside partners. Derive a projection preserving untapped parental continuation, and verify by native trace comparisons and exact population certificates before attempting new identity transfer. Test a fixed resource/relay design on held-out legal frontiers, with coverage and rejection tracked separately. Preserve the founding mathematical rules.
