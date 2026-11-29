# Genesis 1.40 — G-140
## Phase-invariant parent fingerprints and multi-event signal integration

### Scope

The founding kernel is unchanged. G-139 verified parent-event-controlled pairing transfer, but all five certified recurrent cores could drive either single-event output. G-140 separates an invariant description of recurrent identity from a physically realized signal channel. It does not claim that a parent natively measures its own fingerprint, or that its offspring inherit it. Resource geometry, selected parental event sites and relay wiring are prepared externally; all subsequent rewrites are native.

### 1. Exact weighted population bounds

For a fair finite-lifetime recurrent binary organization, let the period phases be i, their exact causal dependencies a -> b have delay d_ab, and c_i count executed occurrences, including possibly out-of-order occurrences. The inherited G-134 event theorem gives c_b-c_a <= d_ab for every dependency. Let v=(alpha,beta) be an integer objective, and let w_i be the change in alpha*N_gamma+beta*N_delta at event i. Mixed creation has w=alpha+beta, gamma annihilation -2*alpha, delta annihilation -2*beta. Sum w_i = 0 for an exact period.

The generalized support bound uses a nonnegative integral transportation matching. Replicate each negative phase -w_a times and each positive phase w_b times. Let D(a,b) be the shortest nonnegative causal delay path. Match source copies to destination copies, with cost D(a,b). For any nonnegative matching multiplicities f_ab with the correct marginals,

    sum_i w_i c_i = sum_ab f_ab (c_b-c_a) <= sum_ab f_ab D(a,b).

For the returned optimum, the solver also constructs an integral feasible count vector by adding constraints c_b-c_a=D(a,b) on matched pairs, checking all causal inequalities and subtracting the common minimum count. The count vector attains the bound. A native replay executes the selected prefix occurrences in reference order and verifies the objective. The inequality holds even for out-of-order occurrences; only the attaining execution uses prefixes. This is a certificate, not an assumption that count vectors enumerate all native states. The proof relies on the inherited complete event-poset and periodic causal characterization.

### 2. Phase invariance

Causal reconvergence (G-135) means every finite native execution from a certified recurrent boundary can be continued to a later isomorphic boundary. Hence the reachable isomorphism classes from every reachable state are identical to those from the original boundary: one inclusion is immediate; the other follows by reconverging and then replaying any reachable history. The exact extrema of every isomorphism-invariant observable are therefore invariant under all finite legal executions.

For each of the five G-136 core witnesses, all cyclic phase shifts were instantiated with the original boundary correspondence. The edge delay under shift j transforms as d' = d + 1[a<j] - 1[b<j], with phase indices rotated modulo the period. All reconstructed phase graphs agreed exactly. The 32 primitive nonzero directions in [-3,3]^2 were checked at each of 144 phase boundaries, for 4,608 exact support values. Native attainment was independently replayed for all 32 directions at the original boundary and eight directions at every other cut: 1,272 certificates, 54,119 attainment rewrites. No mismatches.

An additional 40 random native prefixes (1,560 interactions) were completed to a reference boundary and replayed at that boundary. Their re-rooted fair periods total 2,672 events. These are not merely cyclic phase rotations. Nine directions per new boundary matched the original fingerprint and were attained natively, 360 certificates and 20,735 attainment rewrites. The largest such re-rooted period has 128 events.

### 3. Exact convex hull

For each core P, let R(P) be its reachable pairs (N_gamma,N_delta). Because total population is bounded, R(P) is finite. Obtain an initial polygon from certified attainable extrema. For every convex-hull edge between successive counterclockwise vertices a,b, query the outward primitive integer normal d. If the exact support H_P(d) exceeds d dot a, add the attaining point. Otherwise the edge's supporting half-plane is certified. Repeat. Each violating query adds a point strictly outside the current hull, and finite R(P) guarantees termination. When all edges are certified, the attainable inner hull and the support half-plane outer hull coincide. This is an exact convex hull, not a claim that all its lattice points are reachable.

Results: 45 vertices, 78 support queries, 2,888 native attainment interactions. All five convex hulls differ. The exact total population ranges and example weighted minimum are:

| Parent | Total min | Total max | Gamma + 2 Delta min | Hull vertices |
|---|---:|---:|---:|---:|
| parent | 14 | 76 | 18 | 9 |
| 72 | 14 | 80 | 19 | 9 |
| 264 | 12 | 52 | 14 | 8 |
| 278 | 14 | 74 | 18 | 11 |
| 371 | 14 | 80 | 20 | 8 |

The 72 and 371 parents share total bounds and individual gamma and delta bounds but differ in the exact minimum of Gamma+2Delta (19 versus 20). Thus they cannot have the same recurrent reachable isomorphism class. The five-parent distinction is established by a strict invariant, not merely by differing fixed reference periods or phase graphs.

### 4. Native serial signal integration

A G-139 four-delta relay tap copies the parent's pairing into two input and two output terminals while restoring the native parent successor. In a two-lane bus, connect each stage's two output terminals to the next stage's two input terminals. The parent delta annihilation corresponds to identity permutation, gamma corresponds to transposition. By induction the composite output permutation is transposition iff the number of gamma signals is odd. Every stage restores the parent's own indexed-port pairing independently of its resource side. For disjoint valid taps, the construction uses only native parent annihilations and delta relay annihilations. Exact native comparison to the independent parent and selector successors is required; the local truth table does not establish native availability of arbitrary tap sequences.

For two taps, all four words were independently verified. Each has 25 prescribed-event subsets, 50 transitions and 80 legal construction orders, with all commuting paths converging. The survey examined 808 eligible placement incidences in the five reference periods; a placement may share event sites with another start phase. The experiment retained shortest and longest latency per available word per parent (38 roots; one word unavailable for the original parent in the surveyed class). Every root produced the exact parent successor and expected two-daughter resource continuation. There were 114 delayed native trials, 14,592 postconstruction event-identity comparisons and 3,331 nonconstructor interactions before completion. Root ceilings range from 196 to 272 agents; the largest sampled trial peak was 118. Both output branches occurred for every parent. Nine roots had at least one tap unavailable initially, including two with neither tap enabled.

### 5. Three- and four-stage integration and interventions

The serial geometry was extended to three and four parent events. The survey found 546 eligible placement incidences, adding 53 retained roots (30 three-stage and 23 four-stage). The reduced parent 264 had no four-stage placement in this single-reference-period, simultaneously resident and disjoint endpoint class. This is not a universal obstruction. In total, 1,354 placement incidences and 91 selected native roots were examined. All preserved the parent exactly and produced the selected resource continuation with two daughter components, each containing a newborn from assembly. Both signal outputs were observed in every tested parent across the two-stage cases. The resource wiring and all relay species are fixed across the complete 91-root catalogue. Tap sites and the parent starting phase are prepared and vary.

All 28 local words of length two, three and four were tested: 11,100 reachable prescribed-event subsets, 43,200 transitions, 32,128 commuting-path comparisons and 94,725,440 counted linear-extension incidences. These are combinatorial counts, not individual simulation runs of every order. The exact state graph for prescribed events supports the count. The full native experiment used 273 delayed-order trials, 8,144 nonconstructor events before completion and 34,944 exact postconstruction event-identity comparisons. Construction traces are 9–32 events; 14 roots have at least one initially unavailable tap (two have none enabled). Root ceilings are 196–272, and the maximum sampled trial peak was 120.

The inherited finite-prefix bound is used: parent maximum plus selected daughter continuation upper bound plus twice the number of annihilation events in the prescribed finite prefix. These are conservative prepared-root bounds, and all recorded executions satisfy them.

For each stage of each of the 91 roots, one of its relay principal connections was deleted in a separate intervention (258 tests). A free principal port cannot become connected through an unrelated native rewrite, so the relay can never be consumed. All 33,024 native intervention rewrites preserved this blocked relay and remained below the intact root ceiling. This establishes necessity for completion of the exact prescribed relay-chain transfer; it does not claim no partial resource activity can occur, or prove the disturbed system itself is nonterminating.

### 6. Limitation: the invariant is not yet a native signal

The generalized pairing circuit computes parity of selected annihilation species. All five parent identities can drive both parity outcomes. The species balance M=2A_gamma=2A_delta implies that parity over an entire fixed period is trivial for the five witnesses (A_gamma is 4, 8, 4, 12, 8). A longer bus alone therefore does not automatically encode identity. The externally calculated population-composition hull is exact and phase independent, but the current native channel has no intrinsic access to that hull. No autonomous native observer, self-reproduction or inherited identity has been demonstrated. A fixed site-selection procedure is not yet a readout that works at arbitrary phases. The stage-removal interventions establish a causal role of each prepared relay stage, not a matched identity-only intervention.

### 7. Research integrity and next objective

I selected the weighted directions, hull construction, relay placement class, shortest/longest sample selection, random seeds and replay lengths. An initial reroot script omitted the initial population field and an early relay test incorrectly expected epsilon terminal pairs to be inactive; both were corrected. A final long-chain comparison failed because tuples were compared with JSON lists; this was corrected using a serialization-normalized comparison, then the entire batch rerun. The inherited kernel was not modified. The finite-lifetime phase-graph and confluence proofs are inherited assumptions; independent external review remains outstanding. The 1,354 placement incidences are not unique topologies or an exhaustive search of arbitrary native networks. The local subset count excludes unrelated parent/daughter continuation. The exact convex hull is not the exact discrete reachable population set. The demonstration uses standard library and original kernel only; full observer experiments use NetworkX, SciPy and NumPy.

**G-141 — Native Identity-Selective Readout and Causal Motif Recognition.** Seek a native structural recognizer with a fixed resource interface that reacts to a parent-dependent causal motif rather than an externally chosen phase. Use the certified hull fingerprints as independent identity ground truth. Explore multi-event relationships beyond commutative parity, including causal ordering and noncommuting permutation channels. Require phase robustness, matched-resource interventions, preservation of parent identity, and bounded daughter continuation. Do not claim inheritance until the parent's own persistent structure causally determines the daughter property rather than externally designated tap choices.
