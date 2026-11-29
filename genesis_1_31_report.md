# Genesis 1.31 — G-131: Endpoint-Shape Ancestry and Compensation Expansion

## Objective and outcome

Starting from G-130's connected two-return witnesses, construct additional endpoint shapes with complete annihilation ancestry, and examine the full finite-lifetime twelve-event two-return class. The founding binary kernel was not modified. This phase produced 21 distinct initial native topologies absent from the G-130 reference set, including nine closed witnesses in which all six annihilation phases have a causal path to creation. Their growth capacity remains +6. No intrinsically bounded nonterminating organization was found.

## Path-length classification and conditional class-wide exclusion

Assume a fair exact binary periodic trace of twelve events, six mixed creations, three gamma annihilations and three delta annihilations, all agents eventually consumed, two directed annihilation outputs, and two distinct creation phases reached by those outputs (M=6,R=U=2). By the inherited G-122/G-130 lifetime and endpoint decomposition, every auxiliary origin has one birth-pair edge and either one annihilation-splice edge or one principal terminal. Each component is a path between two principal terminals or a residual alternating cycle in the finite phase quotient. Winding and occurrence lags are intentionally relaxed here. The birth-pair map reverses species; the annihilation splice map preserves species. Terminal origins for a same-species principal pair have equal species, and terminal origins for a mixed pair have opposite species. A path with k splices traverses k+1 birth edges, so annihilation paths have odd k and mixed paths have even k. A residual cycle has even splice count (one birth edge per splice). In the tight-return class, precisely two mixed principal paths have nonzero splice counts: any splice on such a path contributes an annihilation dependency, and every directed return reaches its own mixed event (G-126/G-129/G-130). The other four mixed principal paths have length zero.

There are exactly 12 splice slots, two per annihilation. Six annihilation paths use at least six slots, and two mixed return paths use at least four. Thus only two slots remain. Up to phase relabeling, the exhaustive possibilities are:

| Class | Mixed lengths | Gamma lengths | Delta lengths | Residual slots |
|---|---|---|---|---|
| base | 2,2,0,0,0,0 | 1,1,1 | 1,1,1 | 2 |
| long_g | 2,2,0,0,0,0 | 3,1,1 | 1,1,1 | 0 |
| long_d | 2,2,0,0,0,0 | 1,1,1 | 3,1,1 | 0 |
| long_mix | 4,2,0,0,0,0 | 1,1,1 | 1,1,1 | 0 |

For general finite-lifetime binary periods the necessary endpoint budget is M+2U <= 2M. The class split above is a sharper consequence for M=6,U=2. It does not assume a closed graph or particular residence delays.

### Encoding and necessity of coverage

For each species the 12 consumer slots are a permutation of the 12 birth slots. For each mixed phase j, the gamma and delta consumption slots are indexed by j; annihilation consumes two slots of its species. Birth partners transpose the two binary indices and reverse species. The term origins, birth involution and splice involution are those of G-130. A path is required to start and end at the indexed origins of the same principal event. The four length templates impose those equations for every phase. The permutations enforce distinct origins and their exact fixed pairing.

If the two return entries do not reach every creation via creation-only dependencies, a nonempty creation-only predecessor ideal exists and G>0. If any annihilation lacks a causal path to creation, the G-129 stranded-phase bound implies G>0. For an ordinary zero-splice mixed path the two origins are from the same older birth phase; its dependency is already implied by the immediate birth dependencies of the two consumed agents. All additional mixed-path dependencies target the return entries themselves. Therefore closure from the entries through creation-only edges equals closure in the immediate mixed birth graph. Full coverage can be encoded with integer/bit-vector ranks decreasing along a selected path back to an entry, and full annihilation ancestry with ranks decreasing along a selected path forward to a mixed entry. Ranks need only range over at most six phases. This is a necessary relaxation of any G=0 native witness.

The solver sorts the two consumed slots within each same-species annihilation, and orders annihilation pairs within each interchangeable class; same-species annihilation is symmetric under swapping its consumed agents. Phase relabeling preserves the endpoint equations and reachability. An exceptional annihilation is fixed first within its species, and an exceptional mixed return is fixed first among the two entries. The lex variant additionally compares simultaneous mixed birth/consumer relabelings; a lex-minimal orbit representative satisfies these comparisons. None of these constraints imposes native timing or graph connectedness.

Two SMT encodings share the endpoint algebra but differ in their realization of the splice path: nested total splice lookup versus explicit intermediate endpoint variables and disjunctive local pair equations. Results:

| Class | Nested lookup (30 s) | Explicit strand (45 s) |
|---|---|---|
| base | UNSAT | UNSAT |
| long_g | UNKNOWN | UNSAT |
| long_d | UNSAT | UNSAT |
| long_mix | UNSAT | UNSAT |

The lex variant also returned UNSAT on long_g both and long_g cover-only; its unconstrained long_g query was SAT, supplying a positive control. Pinned witnesses for all four classes are SAT in both encodings and lex variant. Three additional base-class queries (coverage, ancestry, both) returned UNSAT. All query outputs are retained; the original UNKNOWN is not erased. These are solver-backed class-wide exclusions in the stated endpoint model, not independently checkable UNSAT proof objects. In particular, under the inherited endpoint and causal results no fair exact finite-lifetime twelve-event binary period with M=6,R=U=2 can achieve G=0. This does not exclude U=1, R different from 2, longer periods, epsilon rules, or nonperiodic bounded activity without further argument.

## Local endpoint-shape expansion

Starting with the relaxed G-130 endpoint solution, enumerate the distinct assignments reachable by zero, one or two transpositions of consumer slots within each species (all 132 individual transpositions; double exchanges deduplicated). 8,339 unique assignments: 1 +132+8,206. Independent phase audit found 181 phase-valid assignments; 97 have exactly two return entries, of which 57 have complete annihilation ancestry. Those 57 all cover only three of six creations and have G=6. They belong to closed long-path classes (35 long mixed, 22 long delta). Exact colored directed graph isomorphism (species/phase type and entry flag preserved) groups the 97 shapes into nine distinct causal phase graph classes; six classes have complete annihilation ancestry. These counts are not orbit counts of full native geometry.

## Native realization

For the nine phase-graph classes, six orders per class were tested in the inherited paired-open native solver. All 54 timing programs found integer solutions; 12 native SMT queries SAT, 42 UNSAT. The full-ancestry shapes cannot fit the paired-open path class. For the six complete-ancestry long-path classes, eight orders per class were tested using closed wire constraints and the exact directed budget. All 48 integer timing programs returned solutions; nine native SAT, 39 UNSAT. Every successful closed witness has M=6,R=U=2,X=1,Q=0, no shedding, connected initial topology, and complete annihilation ancestry. Every successful witness was materialized through the original kernel. Each was replayed for 64 periods and independently certified with another 64 periods; 32 positive-weight phase repetitions were executed per witness.

| Metric | Result |
|---|---:|
| Native queries | 102 |
| Native SAT witnesses | 21 |
| Distinct initial canonical topologies | 21 |
| New relative to G-130 witness set | 21 |
| Closed complete-ancestry witnesses | 9 |
| Exact recurrence periods | 2,688 |
| Native recurrence rewrites | 32,256 |
| Growth certificate rewrites | 2,240 |
| Independently matched phase edges | 801 |
| Independently matched annihilation-edge lags | 224 |
| Inherited fixed-boundary phase graph controls | 13 |

Example closed witness (first successful row in g131_closed.json): initial 12 agents; maximum selected-period population 18; boundary returns to 12; all six annihilation phases reach future creation, only three creation phases reachable via creation-only paths. Its positive ideal has weight +6; 32 selected phase repetitions reach 204 agents. Exact causal reachability and native lag certificates agree with the independent observer. This is a genuine full annihilation-ancestry recurrence, not full compensation. All closed witnesses have gain 6; open witnesses have gain 6 or 8.

## Reproducibility and limitations

Run `python -m unittest -v test_g131`, inspect JSON evidence, or regenerate the experiments using README_G131.md. Search budgets, seed shape, local mutation depth, graph equivalence, and tested phase orders were selected by the researcher. No claim of exhaustive native topology enumeration is made; only the four abstract path-shape constraints are exhaustive for the stated class. The two SMT encodings use the same libz3 implementation, and standalone UNSAT proof objects were not exported. The inherited event-causality assumptions and endpoint theorem are prerequisites; external mathematical review is outstanding. No autonomous inhabitant, reproduction or inheritance has been demonstrated.

## Next objective — G-132: Return-Entry Cardinality and Expanded Strand-Budget Synthesis

Investigate M=6 with a single effective return entry (U=1, R<=3), using the remaining strand slack and exact single-entry cut criterion; also extend endpoint path-budget partitioning to M=8. Seek a native G=0 counterexample to the smaller-class exclusions. Keep the founding kernel unchanged, and certify any candidate under unrestricted scheduling.
