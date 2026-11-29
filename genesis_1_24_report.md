# Genesis 1.24 — G-124: Annihilation Return-Path Obstruction and Native Realizability

## Scope and disposition

This checkpoint continues G-123 without changing the founding native kernel. The 1,601 entries in the G-123 file manifest were verified on extraction. The results concern binary gamma/delta rules, ideal sufficient fuel and capacity, exact indexed-port topology recurrence, and the inherited G-119/G-120 event causality theorem when a fair period is given. No universal impossibility theorem for binary recurrence, no universal bounded recurrent native witness, and no autonomous inhabitant are established. These results have not undergone external peer review.

The objective is to identify structural reasons for the absence of annihilation-to-creation causal return dependencies in the previous periodic catalogue, and to search for such a return within complete restricted native state graphs. The new result is a general upper bound on directed annihilation outputs per exact period, together with a source-component obstruction and an exact wire-fate test. Finite examples explicitly show that the local mechanism is native and that it is not forbidden in finite computations.

## 1. Polarity and local accounting

Use the inherited G-103 polarity: gamma principal positive, auxiliaries negative; delta principal negative, auxiliaries positive. A directed wire joins opposite signs; a defect joins equal signs. Let H(S) count directed wires, irrespective of whether they touch a principal. A mixed principal-principal wire is directed; a same-species principal-principal wire is a defect.

### Lemma 1 (unique directed ancestry)

In a mixed commutation, each old auxiliary boundary endpoint is replaced by a newborn principal of the opposite species and the same sign. All surviving old wire signs are preserved, including wires whose two endpoints are both transported. The mixed principal wire disappears and four new directed auxiliary-auxiliary wires are created. Therefore H(S')-H(S)=3.

In a same-species annihilation, the four auxiliary boundary ports all have the same sign. The two splice links pair these ports. Each connected component of the local old-wire/splice graph is a path or a cycle (parallel edges are allowed); all old internal auxiliary wires are defects. At most two old wires in a component can be directed, namely the external attachments at its two ends. A component with two surviving endpoints creates an output wire. The endpoint signs differ exactly when one and only one of those attachments is directed. Components with zero or one surviving endpoint create no wire. Hence each directed annihilation output has precisely one incoming directed old wire in its path. This remains true when a path traverses both splice links, since every internal old auxiliary wire is a defect. Two directed inputs in a two-ended path yield a defect; two defect inputs yield a defect. A directed and a defect input yield a directed output. This statement is about polarity, not an absence of additional causal support: a directed output can also inherit the labels of defect inputs.

Let r be the number of directed outputs of a particular annihilation. Each component contains s>=1 splice links. A directed output has one directed input and one directed output, so its net directed loss is zero. Any other component loses at most two directed inputs. The component loss satisfies 0<=d-r_component<=2(s-r_component). Sum over the two splice links; the consumed principal is a defect and adds zero directed loss. The net loss L obeys

    0 <= L <= 4 - 2r.

This proof includes free ports, internal wire cycles and double-splice paths. It does not assume a closed or connected net.

### Local experimental audit

`g124_local.py` exhaustively enumerates labeled port matchings with a designated active pair of each of the three binary rule types. For n=2 and n=3, all partial matchings are enumerated; for n=4, all perfect matchings are enumerated. Tail species are independently enumerated. No isomorphism deduplication is performed. For each, the independent routing construction checks native wire geometry, unique ancestry, output counts and the directed loss inequality.

| Initial agents | Labeled configurations |
|---|---:|
| 2 | 30 |
| 3 | 1,392 |
| 4 | 11,340 |
| Total | 12,762 |

Each rule has 4,254 cases. The 8,508 annihilations cover 13,500 splice components, 5,904 directed outputs with one directed ancestor, and 672 one-ended components. Complete local histograms are in `g124_local.json`. The proof is general; the enumeration is a finite independent control.

## 2. Periodic output-budget theorem

For a nonempty exact binary period, denote mixed event count by M, annihilation count by A, directed annihilation output count by R, and net directed loss of each annihilation by L_i. These counts are invariant under renaming the boundary agents. Population balance gives A=M (and the earlier species-balance theorem gives G=D=M/2). Directed-wire balance and Lemma 1 give

    3M = sum_i L_i <= 4A - 2R = 4M - 2R,
    2R <= M.

This is a necessary structural constraint on any exact binary period, of any length or population, not just the synthesized lifetime classes. No fairness assumption is needed for this counting inequality. Applying its implications for unrestricted growth uses the inherited fair-period event theorem. Each directed output is counted with multiplicity over event occurrences, not as a unique wire topology.

## 3. Exact return-path criterion and mixed source-component obstruction

The G-123 nonbranching wire-routing lemma can be refined by polarity. In the phase-indexed routing graph, vertices are occupied wires before/after each phase, together with event sinks. A surviving or transported wire has one successor; an old auxiliary wire absorbed into a two-ended splice has one successor (possibly shared with another old wire); a consumed principal points to its consuming event; a disappearing wire has no successor. For an exact period, link final wires to initial wires by the specified inverse boundary bijection. An event is a direct provenance parent of another phase exactly when an output tagged by the first event follows this graph to the second event. This is independently checked against G-119/G-123 raw provenance; "direct" here denotes a raw provenance edge, not necessarily a Hasse edge.

Consider an annihilation output whose route reaches a mixed event. The mixed principal wire is directed. If the originating output is a defect, the route must eventually pass through an annihilation producing a directed wire, since mixed commutation preserves the polarity of every transported wire. More generally the route has a last annihilation before the sink, and its output must be directed because subsequent transports preserve polarity. Conversely a directed output routed to a mixed event is itself an annihilation-to-creation direct provenance edge. This proves the equivalence:

    Any annihilation has a causal path to a creation phase
    iff some annihilation has a direct provenance edge to a creation phase
    iff a directed annihilation output eventually reaches a mixed-event sink.

The first equivalence holds because a path from a negative event to a positive event contains a first negative-to-positive edge. A wire-only transport cycle never reaches a sink. In an exact period, a fixed output slot has a unique eventual sink phase (or no sink), including across period boundaries. The set of mixed phases with any direct annihilation provenance predecessor is exactly the set reached by directed annihilation outputs. Its cardinality is at most R <= M/2. Multiple annihilation events may contribute provenance to the same output, so the theorem does NOT bound the number of distinct annihilation ancestors by R. Nor does it prohibit one gate from feeding several creation phases indirectly.

Let C_M be the induced phase graph on mixed events, including cross-period edges regardless of lag. Every source strongly connected component (SCC) of C_M must contain a mixed sink of a directed annihilation output if the period is to be universally bounded under the G-119/G-120 criterion. Otherwise that component has no incoming provenance from any other mixed SCC or any annihilation. It is a positive-weight predecessor-closed phase subset. In particular, if the number s of source SCCs exceeds R, full compensation is impossible; the stronger easily checked sufficient obstruction is s > floor(M/2). For a fair exact period, let U be the mixed phases with no annihilation ancestor. U is itself predecessor-closed; its positive weight gives a lower bound G >= 2|U| on maximum phase-cut gain. If no directed annihilation output reaches a mixed sink, U is all M mixed phases, so G=2M exactly (the total positive weight).

This is a defined-class impossibility theorem for universal boundedness of a supplied fair period. It does not prove that every native period belongs to this class. The existence of an adequately routed directed annihilation output, and the stronger perfect compensation matching, remain native synthesis targets.

## 4. Polarity-resolved trace audit

`g124_routes.py` builds an independent routing graph by explicitly following the two splice links and old-wire components, comparing every predicted output against the native kernel and G-107 splice observer. It then compares the resulting complete set of event provenance edges against G-119 Raw (finite) or the fixed-boundary G-123 phase graph (periodic). The 155 periodic trace records consist of 69 G-122 lineage controls (unrolled periods included), 40 G-122 nearby witnesses and 46 G-123 positive controls; they are records, not 155 distinct topologies. The finite records are the 1,402 G-118 and 340 G-120 catalogue traces.

| Trace group | Records | Events | Mixed | Annihilation | Directed annihilation outputs | Records with A->M | Records with clean A->M |
|---|---:|---:|---:|---:|---:|---:|---:|
| Periodic | 155 | 1,172 | 586 | 586 | 4 | 0 | n/a |
| G-118 finite | 1,402 | 9,564 | 2,760 | 6,804 | 4,324 | 464 | 281 |
| G-120 finite | 340 | 3,241 | 1,309 | 1,932 | 1,697 | 148 | 116 |
| Total | 1,897 | 13,977 | 4,655 | 9,322 | 6,025 | 612 | 397 finite |

The 612 finite records are not necessarily unique across catalogues. Clean means the prefix through consumption of the causal output has neither structurally passive agents nor a mixed-flow cycle, not that the entire path is clean. The finite traces have 1,343 annihilation output incidences reaching mixed events, including 1,122 directed output incidences; 822 output incidences reached a mixed event in a clean prefix. Incidences are not distinct phase edges. In all 155 periodic records the total directed loss equals three times the mixed count; across the catalogue 1,758 directed wires are lost by annihilation. There are 241 mixed source SCC incidences, all unfed. The pure source-count obstruction s>floor(M/2) excludes 34 trace records independently of their actual directed output count; s>R excludes 154. Exact route analysis excludes the remaining one and confirms gain=2M in all 155 records. None of the four directed annihilation outputs in those periodic records reaches a mixed-event sink.

### Explicit finite counterexample to a universal local prohibition

The six-agent G-118 record selected in `examples.clean` starts with delta-delta (agents 1,2) and an initially deferred mixed pair (3,4). The parallel annihilation splice connects (3,0) to (4,0). This wire has opposite signs; its causal predecessor is the delta annihilation. Native execution of (3,4) is then legal. Both steps preserve zero structural passivity and mixed-cycle freedom. A final gamma-gamma step (6,10) terminates the configuration with four structurally passive agents. Thus the counterexample refutes a blanket ban on finite annihilation-to-mixed dependencies, not the periodic obstruction or a claim about lifelong zero shedding. The exact indexed initial and terminal graphs, interaction IDs, output route records, and causal edges are archived. The population trajectory is 6,4,6,4. The proof of the return-path criterion does not assume this finite witness is recurrent.

## 5. Marked-wire search across restricted native closures

`g124_closure.py` explores states reachable under the restrictions of zero structural passivity, unchanged number of free ports, and population at most min(24,N_initial+4). Canonical topology representatives are joined using explicit port-preserving bijections. Each window has a 144-representative node limit. The roots are 27 distinct selected inherited periodic topologies (including all four directed-splice cases or their duplicates) and 48 selected intermediate finite states immediately before a directed annihilation output with a later mixed sink; 24 per finite catalogue. Selection is deterministic, prioritized by initial population and clean-return incidences, and deduplicated by canonical topology across groups. It is not a random or exhaustive universe sample.

Inside each explored SCC, launch a marker at every directed annihilation output and transport it along every retained outgoing arc. The product state is (canonical state, occupied marked wire). The observer tests whether a marked wire is consumed as a mixed principal. Since each arc is labeled with a native pair and a port-preserving map, any finite legal execution inside the window projects to this product graph and any product path lifts. For a hit within an SCC one can append a path back to its start to produce a native closed walk with a causal return; a separate check tests boundary fairness, which is not guaranteed by a closed walk alone. Conversely absence of a hit excludes a causal return on every closed walk in the explored graph (including repeated walks); for complete windows the exclusion covers the entire restricted reachable graph. It does not exclude routes leaving the window. All chosen maps preserve the marker; any alternative native execution is represented by choosing the corresponding pair at each canonical state. The algorithm does not rely on a fixed sequence of event phases or solver UNSAT results.

| Measure | Result |
|---|---:|
| Windows | 75 |
| Complete restricted windows | 65 |
| Node-limited windows | 10 |
| Expanded state incidences | 2,850 |
| Native options | 8,583 |
| Retained edges | 6,443 |
| Excluded by window | 1,207 |
| Node-cap cut options | 933 |
| SCC incidences | 1,836 |
| Cyclic SCC incidences | 27 |
| SCC-internal edges | 2,496 |
| Directed annihilation output starts on internal edges | 72 |
| Distinct product state incidences | 418 |
| Product edge checks | 855 |
| Mixed-event marker hits | 0 |

All six windows containing marked-wire starts completed; the other incomplete windows may conceal additional recurrent components. Among the 65 complete windows, 24 are periodic catalogue roots, 24 G-118 and 17 G-120. The 10 incomplete are three periodic and seven G-120. The zero hits are a complete marked-wire closure result only for the explored graphs, not a statement about unrestricted execution. No new fair period is certified, hence no unrestricted boundedness claim is made. The result files include initial states, selection identifiers, limits and aggregate/per-root evidence; the complete graph is reproducible from source rather than separately stored. No standalone SAT solver is needed for this new phase.

## 6. Integrity and limitations

The founding kernel SHA-256 remains 67ae1afcbac32ca8d6422c95c331dfda5bba367cda8d6d4cfd2b85b9cec1ace2. The new algorithms are external mathematical observers, not changes to the rewrite relation. The tests independently regenerate all local, finite/periodic routing and window evidence. During development an initial periodic observer passed JSON string-keyed boundary maps into an integer-keyed routine; it was corrected by converting the keys. The first full test run also incorrectly assumed zero passivity throughout the finite positive control, though the final annihilation is terminating and leaves four passive agents. The assertion now verifies zero passivity only through the compensated mixed event and verifies the actual terminal state. No source-derived research outcome or kernel rule was changed by these fixes.

The experiments do not include epsilon rules. The earlier binary-projection results remain inherited, not re-proved here. This research studies ideal mathematical topology, not consciousness, intelligence, biology or a physical life process. The source SCC condition is necessary but not sufficient for compensation; a single output may propagate many ancestral labels. A complete compensation certificate still requires the G-120 matching and a fair period. No general nonexistence proof is claimed. Selection and population/node budgets were chosen for this checkpoint, not requested as explicit user parameters.

## 7. Next objective — G-125: Shared Compensation and Mixed-Source Coupling

Instead of adding independent gates to every creation phase, construct periods whose mixed phase graph has few source SCCs and whose limited directed annihilation outputs can reach a mixed source. Require causal propagation to multiple creation phases, then test the perfect compensation matching. Prioritize the boundary case M=2,R=1 with a single mixed source SCC, followed by larger periods. Use explicit marked-wire routing to constrain lifetime synthesis and prove or disprove realizability of these families, keeping the original native rules unchanged. If a positive fair compensated period is found, replay it under varied native choices and perform complete unrestricted weighted closure. Do not treat an abstract graph, a finite gate or a restricted cycle as an intrinsically bounded native inhabitant.
