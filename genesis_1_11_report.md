# Genesis 1.11 — G-111: Weighted active-core forest synthesis

## 1. Scope and integrity

Research question inherited verbatim in substance from G-110: can an active mathematical core renew itself without accumulating permanently inactive material or allowing uncontrolled creation? All 1,411 G-110 manifest entries were independently verified before work. Founding kernel SHA-256 remains `67ae1afcbac32ca8d6422c95c331dfda5bba367cda8d6d4cfd2b85b9cec1ace2`. Only observers, synthesis, native replay and evidence were added. All mathematical claims refer to ideal binary (gamma/delta) native rewriting with sufficient capacity/fuel. No universal bounded nonterminating organization or autonomous inhabitant was found. The evidence is not externally peer reviewed.

## 2. Local forest renewal algebra

An active core is a port-indexed forest of principal dependency trees, rooted at the two endpoints of each active pair, with auxiliary-only boundary matchings. Let A be the active-pair count, and let w be the number of agents newly permanently passive after one native rewrite of the core.

**Commutation theorem.** For a mixed root pair, let f be the number of free auxiliary ports among its four auxiliary slots, c the number of slots connected to a child principal, and h the number of wires internal to those four slots. Then

    w = f
    A' = A - 1 + c + h.

Proof: each old auxiliary slot maps to exactly one newborn principal. A free slot gives a free newborn principal; an internal old auxiliary wire gives a newborn principal-principal pair; a child attachment gives a newborn-child active pair. All other mapped endpoints are auxiliary ports on surviving agents. Every surviving old principal chain either retains an unaffected active root or reaches a detached child principal that is now paired to a newborn. Consequently every newborn principal attached to a surviving auxiliary has an active-root dependency chain; no new dependency cycle can occur. The internal newborn auxiliary-to-auxiliary grid supplies no principal dependency toward a free newborn. Thus precisely the f free newborns become passive; all other old and new agents retain active-root ancestry. Every unaffected old active pair survives, and the listed c+h pairs are precisely the new pairs. In particular, mixed creation is waste-free iff all four root auxiliary ports are occupied in the active core. A full graph attachment to an already passive agent is a free boundary in this statement, by G-110 projection.

**Annihilation theorem.** Detach the two equal-symbol root vertices. At most four immediate child roots are detached; partition their old descendant trees, with sizes s_i. Compute the crossed gamma or parallel delta auxiliary splices, following internal wires as necessary. Each detached child principal becomes (i) free, (ii) paired with another detached child principal, (iii) attached to an auxiliary in a surviving unaffected tree, or (iv) attached to an auxiliary in a detached subtree j. Contract each detached tree to one vertex. In the resulting partial parent map, a child of type (i) terminates at failure, types (ii)/(iii) terminate at success, and type (iv) follows j. Then

    w = sum(s_i for child roots whose chain ends free or repeats a vertex)
    A' = A - 1 + number of principal-principal splice wires.

Proof: internal dependency wires inside each detached subtree remain unchanged; all altered principal connections are at detached child roots. Unaffected trees cannot become detached, since only the consumed pair is removed. Following the contracted map is equivalent to following full principal chains. The G-110 passive criterion therefore selects exactly the indicated whole subtrees. At most four nodes suffice for the contracted decision, once descendant ownership and splice endpoints are known. This is a structural observer, not a new physical rule. `local_predict` uses no kernel rewrite; `observe` compares its predictions with the native successor and independent G-110 passive projection.

These formulas expose a sharp asymmetry: creation sheds at most four newborn agents, while annihilation can strand entire previously active subtrees. Balanced population arithmetic alone is insufficient for renewal.

## 3. Exhaustive and sampled forest synthesis

For n binary agents and a active pairs, fix 2a labelled root endpoints in pairs; inject every other principal into a distinct auxiliary slot, rejecting parent cycles. Enumerate every partial matching on remaining auxiliary slots and every gamma/delta coloring (root-pair order symmetry removed); use exact port-preserving canonicalization, including disconnected graphs. This generates all entirely active binary graphs of that initial population: any such graph can be labelled with its active pair endpoints first and its parent assignment is among the injections. Independent arbitrary port-matching enumeration confirms the complete canonical sets at n=2 and 3. n=4 completeness follows from the construction; no second full arbitrary-matching enumeration was run. Empty cores are already quiescent; a one-agent entirely active core is impossible.

Larger samples use seeded random forest growth (seed 111000+n, 600 attempts per population), random root count and coloring, and auxiliary matching with varying density and sign bias. Deduplication is by exact canonical graph; the sampler is not uniform. Closed and disconnected graphs are included. Every initial active option is checked using the local predictor. A deterministic projected path prefers smaller shedding, then annihilation, then numeric pair order. It stops at a normal form, an explicit mixed directed cycle, a topology return or a finite budget (80 steps / core population 64). Every path lifts to the original native graph by G-110.

| Initial population | Mode | Canonical roots | Normalizing | Growth certificate |
|---:|---|---:|---:|---:|
|2|exhaustive|26|20|6|
|3|exhaustive|416|312|104|
|4|exhaustive|10,358|7,406|2,952|
|6|sample|597|361|236|
|8|sample|599|314|285|
|12|sample|600|314|286|
|16|sample|600|279|321|
|Total||13,196|9,006|4,190|

No path reached a budget, zero return, or positive return before the explicit flow criterion. 3,150 roots already had mixed directed cycles; 1,040 exposed them later. By inherited strong-diamond random descent, reachable normal forms certify termination, not merely termination of one chosen schedule. Explicit mixed directed cycles certify an available unbounded creation path, not that every schedule grows. Therefore each examined root is excluded from the universal bounded-nontermination acceptance criterion. For initial active-core population at most four, the exclusion is exhaustive, even if arbitrary permanently passive material was present in the original full binary graph (projection and lifting). It is not a universal impossibility theorem for larger cores.

Of 13,196 roots, 11,437 have both defect signs, 3,406 are closed and 12,713 connected. 1,345 admit both zero-shedding creation and zero-shedding annihilation among their initial options. 20,100 initial native options checked: mixed 5,002 zero / 4,828 positive; delta-delta 3,060 zero / 2,074 positive; gamma-gamma 3,019 zero / 2,117 positive. These are option incidences, not independent graph counts. Additional local checks occurred on the 27,599 projected classification interactions. An independent replay on unprojected native states confirmed every recorded shedding total, terminal core, peak and normal/growth classification; each of 4,190 growth certificates was extended eight native steps (33,520 additional interactions).

## 4. Complete weighted quotient controls

Initial broad closure attempt exceeded the execution time budget and was stopped; final stated selection uses all n=2,3 roots, indices divisible by 101 at n=4, and indices divisible by 31 among larger sampled roots only if classified terminal. Limits: 64 quotient nodes, core population 16; the full reference uses 256 nodes and population 64. These are observer limits, not kernel modifications.

584 roots: 431 complete bounded-terminal quotients, 24 complete positive-weight growth quotients, 125 core-budget and four node-budget cases. All 431 complete terminal cases matched the independent full-state maximum exactly; highest certified peak in this subset was 14 agents. No complete bounded-active quotient found. The 129 incomplete closures have separate terminal or flow-growth certificates in the full survey; incomplete quotient absence of cycles is never treated as proof. This closure subset is not statistically representative of all roots, especially larger growth roots which were excluded from the final batch.

All 24 finite positive-weight cycles were re-generated from complete quotient graphs. A componentwise exact port-preserving bijection maps each canonical representative into the current projected full state. Each recorded edge is then executed on the unchanged native kernel without deleting passive material. Each cycle was repeated 16 times, yielding 384 period completions and 517 total native interactions including entry prefixes. The core returns canonically while full population increases exactly by the positive edge-weight sum each period. The witness files include full native pair traces and population sequences. These are growth controls, not renewable bounded organizations.

## 5. Exact obstruction to a forest-feature linear ranking

Search restricted to zero-shedding native transitions with both defect signs present and no mixed directed cycle at either endpoint. 932 distinct feature-change vectors were collected. The feature vector includes N, gamma/delta counts, both defect and free-port sign counts, total active pairs and each of three pair types, sum of principal dependency depths, number of leaves and sum of squared rooted-tree sizes. A linear programming search found a convex dependence. Rational recovery and exact fraction arithmetic verified ten native transition witnesses with strictly positive coefficients summing to one, and weighted vector sum exactly zero. The coefficients are 71/1888, 1/4, 65/472, 1/8, 93/944, 47/944, 1/8, 25/944, 1/8, 47/1888. Every witness was independently replayed and checked for all restrictions. If any real linear ranking of these 14 features strictly decreased on every such transition, its change on this positive combination would be strictly negative, contradicting zero. No reliance on floating-point feasibility for the certificate. This does not rule out nonlinear rankings, additional structural features, or rankings on a narrower domain. The ten witnesses are not a connected native cycle.

## 6. Reproducibility, limitations and disposition

`g111_forest.py` (Python 3, NetworkX) reproduces the surveys with `2 partial`, `3 partial`, `4 partial`, and `6 sample 600`, `8 sample 600`, `12 sample 600`, `16 sample 600`. `python g111_validate.py replay`, `closures`, `ranking` reproduce the replay, reduced closure and rank search (ranking also needs NumPy/SciPy; exact certificate verification uses only fractions). `python g111_cycles.py` reproduces cycle lifts. `python -m unittest -v test_g111` passed eight tests, including independent small forest enumeration, generator reproduction, exact rank replay, cycle lift reproduction, full independent replay, kernel hash, and inherited G-093 four-cycle/G-086 sixteen-exchange regressions. Larger generator and closure runs were executed once, not rerun by the unit suite. The first broad closure batch timed out; final results use the narrowed selection above. Research was executed in the assistant environment with no human-side execution needed. No changes to the founding laws, scheduler, or inherited files. No renewable useful computation, life, intelligence or autonomous computational inhabitant has been established.

## Next objective — G-112: Zero-shedding dependency exchange and bounded renewal

Exploit the local annihilation contraction and waste-free commutation criterion to synthesize *coupled* root-tree exchanges, rather than single productive roots. Focus on active-core population five and above, with both defect signs, no initial mixed cycle, occupied mixed-root slots, and annihilation splices that re-anchor every detached subtree. Investigate zero-shedding mixed-normal/annihilation-normal macro edges with native intermediate checks, and search for repeatable cross-root transfer of dependency ownership. Test topology-sensitive nonlinear rankings or boundary-permutation invariants that distinguish the exact G-111 feature obstruction. A candidate period must have exact native recurrence with zero passive accumulation; complete unrestricted weighted closure without quiescence or positive SCC edges remains the acceptance criterion for universal bounded nontermination. Do not encode a renewable system into the kernel. The question: can trees exchange their dependency roots while regenerating the conditions that permit their own future exchanges?
