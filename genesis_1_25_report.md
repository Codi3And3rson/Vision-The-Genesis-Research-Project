# Genesis 1.25 — G-125: Shared Compensation and Mixed-Source Coupling

## Scope and disposition

G-125 investigates whether the G-124 directed annihilation budget can support multiple creation phases through a shared return. All 1,613 G-124 manifest entries were verified at extraction. The founding kernel remains unchanged (SHA-256 `67ae1afcbac32ca8d6422c95c331dfda5bba367cda8d6d4cfd2b85b9cec1ace2`). The results below concern the ideal binary native rewrite relation, with sufficient fuel and capacity. They do not demonstrate intrinsic bounded nontermination, life or intelligence. Results are not externally peer reviewed.

## 1. Exact saturation lemma

Reuse G-124 notation: M is mixed creation count, A is annihilation count, R is the number of directed annihilation outputs, L is the net directed-wire loss in annihilations. Periodicity implies A=M and L=3M. For an annihilation the two auxiliary splices form components. A component uses s=1 or 2 splice links; it has d directed old wires and r=0 or 1 directed new wire. G-124 proves d<=2, d-r>=0 and d-r<=2(s-r). Its proof is by alternating paths/cycles of old wire links and fixed splice links; every internal old wire joins auxiliary ports of identical sign and is a defect. Directed input wires can only occur at external ends. For a component with two external ends the sign parity gives r=1 iff d=1. For a component with fewer than two external ends r=0 and d<=1. Therefore equality in d-r<=2(s-r) occurs precisely for s=1 and two external ends, with either d=2,r=0 or d=1,r=1. In particular a two-splice component cannot reach equality (if r=1 its loss is zero but the bound is two; if r=0 its loss is at most two but the bound is four). Thus L_i=4-2R_i iff both splice links separately connect two external old wires and each has at least one directed input. In a periodic trace, all per-event deficits are nonnegative and

    sum_i [4-2R_i-L_i] = M-2R.

When R=M/2 every deficit vanishes. This provides a purely local necessary and sufficient constraint for saturation *in a valid exact period*. The new SMT helper directly enforces these external-attachment and polarity constraints, without introducing new native laws. Exhaustive local verification uses the same domain as the annihilation portion of G-124 (2/3-agent partial matchings, 4-agent closed matchings, distinguished active pair, both species, all tail colorings). 8,508 local cases; 1,680 satisfy equality. The three saturated (R_i,L_i) categories are (0,4):48, (1,2):672, (2,0):960. These are labeled local records, not globally distinct graphs.

## 2. Single-entry compensation theorem

Let H be the finite phase dependency graph of a supplied valid fair exact binary period, with M creation phases C of weight +2 and M annihilation phases A of weight -2. Suppose all direct edges from A into C target at most one creation phase t. If none exist, G=2M by G-119/G-120. Otherwise let K be the set of annihilation phases that reach t in H, and B the set of creation phases reachable from t in the creation-induced graph H[C], including t.

For any a in A and c in C, if a reaches c, any path from a to c has a first and last transition from A to C. Both target t. The prefix proves a in K and the suffix after the last transition proves c in B. Conversely for a in K and c in B concatenate the paths. Thus the complete annihilation-to-creation reachability relation is exactly K x B. The maximum compensation matching has cardinality min(|K|,|B|). Applying G-120 with equal phase weights gives the exact gain

    G = 2 (M - min(|K|,|B|)).

For a fair period this implies G=0 iff all M annihilations reach t and t reaches all M creations through mixed-only paths. The theorem also applies if multiple directed outputs feed the same target; it does not require a single physical wire. G-124 establishes that R=1 is sufficient to restrict direct return targets to at most one. Importantly, many annihilation phase labels may merge into the same return wire, so R is NOT an upper bound on the number of annihilation ancestors. This removes the mistaken inference that M=2,R=1 necessarily prohibits compensation just by counting physical outputs.

Independent abstract checks: enumerate all loopless directed graphs on four fixed phases with at most one A->C target (1,792 graphs), and sample 150 eight-phase and 150 twelve-phase graphs using seed 125001 and the same target restriction. Each of the 2,092 cases agrees with explicit pair reachability and the inherited maximum-ideal calculation; the 1,792 four-phase cases additionally agree with exhaustive ideal enumeration. 601 bounded abstract cases, 1,491 with positive gain. These are combinatorial controls, NOT native realizations.

## 3. Complete finite minimum-period template search

M=2,R=1 forces saturation. Use all 432 G-121 base lifetime assignments (three phase orders modulo rotation; both species assignments with the annihilation slots ordered), plus all eight possible single-slot one-extra-period residence delays for every assignment (3,456), totaling 3,888. No persistent scaffolds. Symbolic wire equations and periodic boundary map are inherited from G-121/G-122; G-125 adds the exact saturation lemma. For each SAT result query the necessary conjunction of (i) one mixed-only source SCC (for two creation vertices this is equivalent to at least one cross-phase creation-to-creation edge), (ii) at least one direct A->C return edge. All 16 SAT templates are UNSAT under the conjunction, so the balanced query is unnecessary by implication. The other 3,872 templates fail saturation. All queries returned definite results with 3,000ms per-call timeout. Base: 432 UNSAT. Delayed: 3,440 UNSAT, 16 SAT. These are exact exclusions for these lifetime classes, not for arbitrary four-event periods with more delays, nor for all native periods.

The 16 SAT templates were then enumerated using exact initial-wire blocking clauses; all completed with UNSAT after a single model each, totaling 16 models and 16 distinct canonical initial topologies. Every witness has six boundary agents, two mixed-source SCCs, one directed annihilation output that never reaches creation, and G=4. Native replay checks full indexed-port correspondence, zero structural passivity throughout, and service of all boundary active pairs. Each witness repeated 64 periods (1,024 periods; 4,096 interactions total), peak 8 agents; each also completed 32 mixed-cycle growth steps (512 total). These are selected recurrent executions with unrestricted growth, not intrinsically bounded organizations. The model files contain the actual initial graphs, traces, maps, causal and replay evidence.

Larger saturation controls: all 46 known-unrolled eight- and twelve-event templates in G-123 (23 each) were queried for R=M/2, all UNSAT at 4,000ms per-query timeout. This excludes saturation for these templates, not lower-R solutions or arbitrary larger periods. No additional solver UNSAT proof objects are exported; the exact SMT-LIB is reproducible from source and specifications.

## 4. Finite native shared-compensation controls

Use all 1,402 G-118 and 340 G-120 finite trace records. Reconstruct native direct event provenance with the G-119 Raw observer. A shared mixed event has at least two distinct direct annihilation parents; a coupled event has a direct annihilation parent and a subsequent distinct mixed descendant along a path containing only mixed events. Clean means the prefix through the relevant event is free of structurally passive agents and mixed-flow cycles. These finite records may overlap across catalogues.

| Quantity | Result |
|---|---:|
| Records | 1,742 |
| Native events | 12,805 |
| Records with shared mixed event | 210 |
| Records with clean shared mixed event | 127 |
| Shared event incidences | 270 |
| Clean shared incidences | 166 |
| Records with coupled event | 308 |
| Records with clean coupled event | 150 |
| Coupled event incidences | 498 |

The archived six-agent shared witness (G-118 index 3) performs gamma annihilation (1,2), delta annihilation (3,4), then mixed (5,6). Its direct event parents are {}, {0}, {0,1}. Exactly one directed annihilation output is produced, and that output reaches the mixed principal. Both annihilation labels reach the mixed phase. No permanent structural shedding or mixed-flow cycle occurs through this three-event prefix. This is a concrete counterexample to a blanket one-output/one-compensation-label restriction. It is not population- or species-balanced and is not a periodic witness.

A separate six-agent coupled witness (G-118 index 43) has phases A,M,A,M and parents {},{0},{1},{1}: its first annihilation causally reaches the second mixed event through the first mixed event. An eight-agent initial witness (G-120 index 44) realizes both sharing and propagation in a clean 14-event prefix, with target mixed event 6 having direct annihilation parents 2 and 4 and a mixed-only causal path to mixed event 13. These demonstrate the native mechanisms separately and together, but none returns to its original topology in the certified prefix.

## 5. Verification and limitations

The new source is external observer/synthesis code. All inherited source and evidence files are preserved, and the new manifest verifies the cumulative archive. The test suite independently recomputes the local, finite, gateway and model evidence; it repeats all larger queries and a selected subset of the minimum-period queries, plus inherited regressions. The full 3,888-query sweep was executed once in the production experiments, not repeated in its entirety in unit tests. The first gateway experiment omitted explicit imports of the inherited maximum-ideal routines, which was corrected before final evidence generation. No kernel change was involved. Sampling, observer limits, fixed phase labels and per-query timeouts are research choices. The four-event exclusion is restricted to zero or one extra residence slot; multiple delays and general longer periods remain unresolved. Epsilon interactions were not newly tested. No external peer review or intrinsic native boundedness certificate exists.

## 6. Next objective — G-126: Slack-Budget Shared Return and Mixed-Component Synthesis

The saturation lemma removes the minimal no/one-delay target but not all lifetime classes. Investigate larger periods with a nonzero directed-loss deficit M-2R, starting at M=4,R=1 (eight events, slack two). Require a single-entry gateway with all four negative ancestors and all four mixed descendants, and encode mixed-source coupling before expensive full compensation. Use the finite shared and propagated controls to guide synthesis of return paths that can regenerate. Distinguish exact finite exclusions from a universal theorem, and subject any fair exact compensated period to native replay and complete unrestricted weighted closure. Preserve the founding kernel.
