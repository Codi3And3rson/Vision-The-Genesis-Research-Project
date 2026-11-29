# Genesis 1.27 — G-127: Multi-Entry Phase Cover and Two-Return Synthesis

## Scope and result

G-127 targets an eight-event, finite-lifetime binary period with four mixed creations, four same-species annihilations (two of each species), two directed annihilation outputs, and zero directed-wire deficit: M=4, R=2, sigma=0. The founding kernel is unchanged (SHA-256 `67ae1afcbac32ca8d6422c95c331dfda5bba367cda8d6d4cfd2b85b9cec1ace2`). All 1,657 entries in the G-126 manifest were verified prior to work and again during tests. All mathematical claims concern ideal sufficient capacity/fuel. No intrinsically bounded recurrent organization was found. The binary scope and inherited event-causality assumptions are unchanged.

## 1. Exact multi-entry cut compression

Let P be the creation phases, N the annihilation phases, with |P|=|N|=M and weights +2/-2. In the periodic phase graph let E be the creation phases with a direct edge from an annihilation. For t in E define K_t as the annihilation ancestors of t in the complete phase graph, and B_t as t and its descendants in the creation-only induced graph. Every directed path from N to P has a last transition from N to P. Thus the annihilation-to-creation reachability relation equals the union of rectangles K_t x B_t. Inclusion in either direction follows by concatenation or last-entry decomposition; cycles do not invalidate the argument.

For S subset E, define P_S = P minus union_{t not in S} B_t and K_S = union_{t in S} K_t. Then the exact maximum weight of a predecessor-closed phase set is

    G = 2 max_{S subset E} (|P_S| - |K_S|).

Proof: for every S, take the ancestor closure of P_S (including P_S itself). Its negative ancestors belong to K_S by the rectangle identity, and it contains at least P_S in positive phases. Its gain is at least the proposed value. Conversely, given any predecessor-closed ideal I, choose S = I intersect E. Every positive member of I lies in P_S (otherwise it would require an excluded entry) and K_S lies in I. Its gain is at most the value for S. The two bounds imply equality. This is a compression to 2^|E| cuts, not a claim that enumerating them beats the polynomial min-cut algorithm in general. The G-125 single-entry formula follows as a special case.

For two entries, the four cuts give:

    G/2 = max( M-|B1 union B2|,
                M-|B2|-|K1|,
                M-|B1|-|K2|,
                M-|K1 union K2| ).

Consequently G=0 iff both unions cover their entire respective phase sets and |B1 minus B2| <= |K1|, |B2 minus B1| <= |K2|. Full positive coverage alone does not establish compensation. E.g., two creation phases each depend only on the same single negative phase: both are covered but G=2. These statements concern the supplied fair exact periodic trace and G-119 event-causality/phase-cut theorem, not arbitrary invented phase graphs as native realizations.

Independent controls: 4,096 loopless directed graphs on four labeled phases (all 2^12 possibilities), and 200 each on 8, 12 and 16 phases (two permitted entry targets, seed 127002). All 4,696 compressed results equal independent integral min-cut. All 4,296 four- and eight-phase results additionally equal explicit ideal enumeration. Self loops are irrelevant for predecessor-closed sets. The complete catalogue histogram and positive/negative abstract controls are in `g127_cover.json`.

## 2. Exhaustive two-entry ancestral phase cover

The inherited G-126 handshake identifies creation targets requiring a directed annihilation return, for finite-lifetime exact native periods. For four mixed phases, assign each mixed gamma/delta consumption slot injectively to one of eight species-appropriate birth slots. There are 8P4=1,680 injections per species, 2,822,400 ordered pairs. Choose two distinct proposed return entries; other phases must have matched ancestral phase and port indices. For each clean phase, add the two creation birth predecessors and the shared ancestral creation predecessor, exactly as in G-126. A path from an entry to a nonentry uses only these known edges after its last entry. Thus coverage from the entry set is determined by the clean-phase edges; unknown incoming edges into entry phases cannot increase coverage. This is a necessary lifetime-level filter, not a sufficient native realization constraint.

C++ enumeration gives:

| Measurement | Count |
|---|---:|
| Ordered injection pairs | 2,822,400 |
| Candidate (assignment pair, unordered entry pair) combinations with clean phase/port matches | 564,720 |
| Cover exactly 2 creation phases | 280,800 |
| Cover exactly 3 creation phases | 148,800 |
| Cover all 4 creation phases | 135,120 |
| Full cover with exactly 2 structural matches | 42,384 |
| Full cover with exactly 3 structural matches | 55,584 |
| Full cover with exactly 4 structural matches | 37,152 |
| Full cover and feasible timing mismatch at exactly the two entries | 49,680 |

For a structurally matched phase j, the timing row over the eight mixed-slot lags is h_j = l_g(j)+l_d(g[j]//2)-l_d(j)-l_g(d[j]//2). Clean phases require h_j=0. For a proposed entry with structurally matching indices, h_j must be nonzero. A structural mismatch already suffices for a failed handshake regardless of lag. A nonzero row on the nullspace of the clean rows is necessary for that timing failure; it is also sufficient jointly for two failures over Q, since finitely many proper linear subspaces cannot cover a rational vector space. C++ uses fraction-free row elimination, independent NumPy uses integer Gram determinants (rank zero, one, or two). They agree exactly on every aggregate count, without floating point rank estimation. The sum of every timing row's coefficients is zero, so feasible rational lags can also be scaled to integer lags and shifted positive. Explicit enumeration of eight lag values in {1,2} verified every survivor: 42,384 with both structural failures use all lag=1; 7,296 with both timing failures admit maximum lag=2. No full-coverage assignment with exactly one structural and one timing failure survives. This is an exact exclusion for the mixed structural/timing failure class, independent of arbitrary residence delays, not an exclusion of all two-entry periods. Counts are labeled assignments/entry pairs, not distinct native topologies. The remaining annihilation consumption slots, phase order, and native wire constraints are not enumerated by this proof.

## 3. Native eight-event synthesis

Seed 127001. Generate consumer swaps around the G-126 periodic-return witness and 12 composed pairs of G-125 saturated four-event controls. Separately select 600 phase-cover survivors from the exhaustive C++ catalogue, choose balanced phase orders and allocate unused slots to annihilation, then choose minimal residence or one/two added mixed-slot lags with the required exact handshake failures. The 600 generated abstract-cover records all have full cover. Deduplicate entire specs. 1,919 emitted distinct templates across all groups, of which 1,044 have exactly two failed handshakes. Of those, 600 have full coverage, 406 cover two phases, 38 cover three. All 1,044 tested with the inherited exact periodic indexed-port equations, principal occupancy, G-125 saturation constraints (two external splices with at least one directed input per splice), and initial connectedness rank constraints. Budget 2,000 ms per SMT query, four worker processes; no unknowns. The initial stratified batch contained 98 (67 full coverage), and the remaining batch 946 (533 full coverage). All 1,044 UNSAT. Twelve pinned disjoint compositions of saturated controls are SAT under the saturation constraints without requiring connectedness; they have R=2 but no required mixed returns. For all 600 full-cover templates repeat the saturation query without the connectedness restriction: all UNSAT. Total negative native queries 1,644, not 1,644 distinct templates. These are solver-backed finite exclusions of the generated templates, not standalone UNSAT proof objects or a universal native impossibility theorem. The entire generated two-failure set is tested, but it samples the much larger combinatorial class. `g127_search.json`, `g127_remaining.json`, `g127_relaxed.json` preserve all queried specs and outcomes.

## 4. Native multi-return control and cross-component coupling

Compose two copies of the G-126 positive single-return witness with alternating events. This is a disjoint 20-agent, 16-event period with M=8, R=2, sigma=4, not the requested saturated M=4 target. The two return entries are phases 6 and 7 (zero-based); ancestry K6={8,14}, K7={9,15}, coverage B6={6}, B7={7}. Gain=12, exact repeated native topology with no shedding, fair schedule and maximum population 28. Replay 64 periods (1,024 native rewrites), and the phase-cut ideal 32 repetitions (192 rewrites), giving population 404 from 20. Growth extension: 32 additional mixed-cycle steps to population 84. The disjoint control is deliberately not claimed as a connected self-regulating organization.

Enumerate all 15 x 15 x 2 = 450 single wire cross-switches between the two initial copies, maintaining valid port matchings. Eight remain disconnected (cutting bridges can cause this), 344 connected variants block the prescribed trace, and 98 complete the 16 legal events but fail the fixed boundary correspondence. None preserves the prescribed exact period. This does not classify alternate traces or multi-switch couplings. An initial test assumption that every switch connects both components was corrected by explicitly testing connectedness. Two file-handle resource warnings in tests were removed by using Path.read_text. No kernel changes resulted.

## 5. Verification and disposition

`test_g127.py` contains 12 tests, reproduces both exhaustive phase enumerations, all integer witnesses, all abstract cut controls, catalogue generation and coverage, cross-switch controls, pinned controls, selected SMT queries, G-126 single-entry regression and full inherited hash integrity. Final run: 12/12 pass, 10.542 seconds. Full native query sweeps were executed separately; the unit tests do not rerun all 1,644 queries. All results generated in the research environment. No external peer review, no new epsilon experiments, no universal bounded candidate, and no autonomous inhabitant. Abstract phase graphs, native finite periods, and intrinsic boundedness are separate claims.

## Next objective G-128 — Multi-Entry Slack Synthesis and Compensation-Cover Balancing

Move from the saturated eight-event class to M=6, R=2, sigma=2 (12 interactions). Use the exact four-cut criterion to prioritize ancestry coverage and avoid overlapping obligations that leave a positive ideal. Construct multiple required returns from mixed-slot ancestry and explicit causal compensation, then verify connected native recurrence and unrestricted weighted quotient closure. Consider actual G-126 return motifs, multi-switch coupling and nonsaturated splices. The larger phase-slot space must be sampled or reduced by proven symmetries, not called exhaustive without evidence. Keep the founding kernel unchanged.
