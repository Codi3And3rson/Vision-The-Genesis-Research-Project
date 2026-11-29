# Genesis Seed 0.99 — G-099: mutually forced color-loss barriers

## Executive result

Local native mutual barriers are feasible. No bounded, continuously active recurrent organization was established. The founding kernel is byte-identical to G-098. All graph construction occurs before execution; every dynamic transition is a native `Universe.rewrite`. Host capacity/fuel are observer budgets and never used to prove positive closure.

The experiments generated 24,109 layout records, 24,099 distinct indexed-port graph isomorphism classes (10 overlaps between six-agent burst families). Of these, 4,555 have a full negative certificate: 2,603 terminating, 1,952 with a proven unbounded reachable population. The other 19,544 fail the specific local balanced-burst contract; their global boundedness/termination is not classified by this experiment. No universal impossibility theorem follows.

## 1. Accounting and sibling obstruction

For binary-only nets, a gamma-delta commutation increases each binary count by one; a same-color annihilation decreases its corresponding count by two. Thus `Delta G=C-2 A_g`, `Delta D=C-2 A_d`, `Delta N=2(C-A_g-A_d)`. A cycle with one commutation and one annihilation of each color decreases population by two, hence cannot be repeated indefinitely without material or other compensating interactions. A population-neutral block with both color losses has at least two commutations, one gamma annihilation and one delta annihilation. In a true binary-only exact recurrent period, `C=2 A_g=2 A_d`. With epsilon present the general necessary balance is `C=2 A_g+E_g=2 A_d+E_d`, `E_g+E_d=2 A_e` where E denotes binary-epsilon erasure counts and A_e epsilon-epsilon annihilation. The binary-only minimum is not a claim about arbitrary epsilon-containing paths.

One mixed pair produces two deltas p,q and two gammas r,s. The four internal wires are p1-r1,p2-s1,q1-r2,q2-s2. Remove one delta by annihilation with an external delta cleaner and one gamma by annihilation with an external gamma cleaner. Neither rewrite consumes either remaining newborn, so their mutual auxiliary wire is untouched. If the surviving newborns meet principal-to-principal, this is the G-095 one-pair growth cycle. Native commutation reproduces that motif and adds two agents, hence arbitrarily large finite populations are reachable. This conditional obstruction does not apply if intervening rewrites consume or alter the surviving agents, or if the next mixed pair uses different agents.

## 2. Single-commutation cleanup grammar

Fixed initial agents 1 gamma, 2 delta, 3 delta cleaner, 4 gamma cleaner; wires 1.0-2.0, 1.i-3.0, 2.j-4.0 for i,j in {1,2}. Four-agent family enumerates all partial matchings of the remaining six auxiliary ports for all four orientations, deduplicating by exact indexed canonical topology. Larger 6,8,10-agent families attach extra agents using connected tree-first generation and partial matching of remaining ports, excluding additional initial principal-principal edges. Epsilon is allowed in sampled tails. Seed and attempt counts in code/results.

Native local audit executes the initial commutation, verifies that both designated cleaner pairs are active, executes both cleanup orders, checks canonical equivalence, and records mixed active pairs before and after each cleanup. `mutual_sibling` and `mutual_external` mean the selected cleanup square has no mixed pair before either cleanup is complete and at least one mixed pair after both. This is a local square, not a guarantee against arbitrary additional nonmixed actions in the surrounding graph.

| Initial size | Layouts | No mixed after | Early mixed | Sibling handoff | Other successor handoff |
|---|---:|---:|---:|---:|---:|
|4|304|248|40|16|0|
|6|397|288|92|4|13|
|8|400|269|116|1|14|
|10|400|273|116|0|11|
|Total|1501|1078|364|21|38|

All 21 sibling handoffs have directed growth certificates. Of 38 other-successor handoffs, 16 terminate and 22 have growth certificates. Total 1,239 terminating, 262 growth-certified (one required refinement). No exact alternating barrier recurrence.

## 3. Serial dual initial gates

Construct a sole active same-color pair whose designated splice exposes an opposite same-color pair, whose splice exposes a mixed pair. Exact six-agent grammar: kinds (c,c,other(c),other(c),gamma,delta), initial edges 1.0-2.0,1.1-3.0,2.(2 if c=gamma else 1)-4.0,3.1-5.0,4.(2 if other(c)=gamma else 1)-6.0. Enumerate all partial matchings of eight remaining ports for both choices of c. Larger samples attach additional agents before execution. Exclude initial layouts where the first splice creates an extra active pair beyond (3,4). The second splice always exposes (5,6); additional active pairs at this latter point are allowed.

| Initial size | Layouts | Terminating | Growth-certified |
|---|---:|---:|---:|
|6|1528|672|856|
|8|395|213|182|
|10|367|243|124|
|Total|2290|1128|1162|

Both local-family screens use G-098 alternating restricted normalization, max 48 agents, 120 rewrites per phase, 24 phases. If a repeated (protected color, canonical graph) is found, exact unrestricted closure is required; none was found. A fully terminating native prefix establishes termination under all unlimited-resource schedules by the local diamond property from G-097. A growth certificate establishes unbounded reachable population, not growth under all schedules. Two overflow records in these families were resolved by separate native embedded-pump searches, not classified based on overflow alone. The cleanup witness has six agents, five rewrites, +10 agents/period in a delta-preserving reduction; the dual witness has five agents, four rewrites, +4 agents/period in a gamma-preserving reduction. Both replayed eight periods. See `g099_refined*.json`.

## 4. Balanced two-commutation burst

Initial two mixed active pairs (1,2),(3,4), with two binary agents of each color. Four-agent family exhaustively matches the remaining eight auxiliary ports (connected graphs only, canonical deduplication). Larger samples attach additional agents with tree-first construction and optional matching. Native local screen executes both original commutations in each order; if another mixed pair is exposed before or immediately after those two, reject this local contract (`early_mixed`, not a proof of infinite growth). Otherwise enumerate all enabled gamma-annihilation / delta-annihilation pair choices. For each choice, execute both cleanup orders. A `strict_handoff` requires no mixed pair after either selected single cleanup and a mixed pair after both. `strict_return` additionally requires the exact initial canonical graph. Other enabled nonmixed pairs need not be excluded at this preliminary screen.

| Initial size | Records | Early mixed | Missing barrier | No strict handoff | Strict handoff |
|---|---:|---:|---:|---:|---:|
|4|365|307|10|48|0|
|6|797|680|41|75|1|
|8|800|688|30|82|0|
|10|800|676|59|65|0|
|Total|2762|2351|140|270|1|

The one strict sample is among the exhaustive six-agent family below.

### Exhaustive six-agent cleaner-placement family

Two initial mixed pairs as above, plus delta cleaner 5 and gamma cleaner 6. Fixed wires 1.2-5.0 and j.1-6.0 for j=2 (same original pair) or j=4 (separate original pairs). The two orientations are fixed, not all conceivable cleaner orientations. Enumerate every partial matching of the ten remaining auxiliary ports, keep connected configurations, deduplicate exact canonical topology. 17,556 distinct graphs; ten overlap the larger sampled family. All fixed templates are reproducible via `g099_exhaustive.py`.

| Template | Early mixed | No strict handoff | Strict handoff | Total |
|---|---:|---:|---:|---:|
|Same pair|5072|2960|704|8736|
|Separate pairs|5216|3544|60|8820|
|Total|10288|6504|764|17556|

No exact local return. Of 764 strict handoffs, 432 have directed growth, 96 embedded growth, 236 terminate (full G-098 alternating-phase classifications). Thus all 764 are ruled out for universally bounded persistent activity, not merely unable to satisfy one selected period.

### Literal all-order prefix audit

For each of the 764 strict handoffs, traverse every native active-pair choice until the first newly enabled mixed pair beyond the two initial ones, or a depth-four endpoint. Protected exposure requires both original mixed pairs have been consumed and the rule multiset is exactly {gamma-delta:2,gamma-gamma:1,delta-delta:1}. Earlier exposure is `premature`. If no new mixed pair is enabled at depth four and there are active pairs, label `late` (not necessarily wrong computation, but violates this exact four-rewrite target). A quiescent endpoint is also a failure. No memoization. 23,332 prefix visits; 5,984 protected endpoints, 4,712 late endpoints, 128 premature endpoints, no quiescent endpoints in this prefix set. Counts are prefix occurrences, not distinct topologies. 352 candidates have eight protected orders each and exactly one canonical protected boundary, with no other outcomes. None returns to its initial graph. Of those 352: 176 directed-growth, 64 embedded-growth, 112 terminating. This is the strongest positive local barrier result. It does not establish continuing feedback or productive work.

Example (strict index 0): kinds 1 gamma,2 delta,3 gamma,4 delta,5 delta,6 gamma. Edges 1.0-2.0,1.2-5.0,2.1-6.0,3.0-4.0,3.2-5.1,4.2-6.1. Eight valid prefix orders. Representative sequence (1,2),(3,4),(5,8),(6,9), population 6 -> 8 -> 10 -> 8 -> 6. Final native agents 7,10,11,12,13,14. Active mixed (12,14), connected at both principal ports and aux2-aux2. G-095 directed growth proof applies immediately, despite exact population balance and protected prefix.

## 5. Validation and limits

All 24,109 generated layout records reproduced, 24,099 distinct. All local statuses rederived; 764 strict local prefix records independently rerun, 23,332 visits. Independent reduction audit covered 4,555 full classifications, 9,707 phases, 16,524 saved native prefix rewrites, 7,755 alternative finite restricted normalizations (14,456 rewrites), 1,950 inherited/cached growth witnesses (8,788 rewrites), 2 new pumps (72 rewrites across eight rounds), 9 refinement-prefix rewrites, 77 complete literal restricted paths in 60 cases and 17 local diamonds. The new catalogue includes G-098's ten refined pumps and retains G-098 indices for inherited records. Nine unit tests passed: six G-099 tests and three inherited service/feedback tests (G-093 four renewal cycles, G-086 four and sixteen exchanges). Tests re-ran both pump searches, all layout and prefix audits, replayed all full witnesses and 110 stratified complete classifications, not all full classifications from scratch.

During development the larger serial-dual family could expose an additional active pair on the first splice; the generator observer was corrected to exclude those cases. The preliminary burst status `early_growth` was renamed `early_mixed` to avoid confusing local exposure with proof of unboundedness. The two larger overflow cases were resolved with explicit finite growth certificates. No further unrestricted closure was needed because no alternating recurrence candidate survived. Full global classification is restricted to the 4,555 records indicated above. Exhaustive claims apply only to specified fixed templates, not all six-agent nets or all architectures. No externally imposed scheduler is used to claim recurrence. The kernel has not been changed. No meaningful register operation, renewable metabolism or independent reproduction established.

## 6. Next objective — G-100

Causally linked balanced renewal bursts: unlike the two independently active mixed pairs tested here, seek a sole mixed interaction which necessarily generates a second mixed interaction involving a different lineage, then native loss barriers before the next burst. Vary gate orientation, ancestry and number of commutations, not only fixed cleaner placement. Require exact recurrence between boundaries, full untruncated reachable-state closure, no quiescent or overflow states, no embedded growth certificates, and only then a repeatable information transformation. The negative results justify changing the architectural family, not changing the founding kernel or declaring the original laws impossible. A future experimental universe should be separated from the immutable baseline if evidence eventually warrants it.
