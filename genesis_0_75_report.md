# Genesis 0.75 — G-075: Fused collector and output protection

## Result and scope
The compact G-074 integrated architecture is reduced from 16 to 14 packet agents per exchange, and from 14 to 12 net consumed agents. All five role loops regenerate, the downstream native gamma output is received only after the release role is restored, the G-072 native-born gamma/delta-anchor receipt is retained, and the next input is causally gated. The intermediate collector-to-source interface is fused, not preserved as a separate protected native gamma carrier. Thus the material target is met at the revised integrated boundary, but not with strict equivalence of the G-074 intermediate carrier interface. G-072 already achieves 12 net consumed agents; there is no improvement below that benchmark. No autonomous acquisition, reproduction, or indefinite operation is claimed.

## Exact construction
Start with G-074 compact integrated world. Remove delta adapter A and gamma cleaner J at initialization, replacing the D2-A0, A1-J0, A2-J1, J2-X0 edges by D2-X0. X remains gamma, X1 connected to the original source principal (or prior source successor continuation), X2 to source token Y0. D1 connects to the next collector continuation. T/H/D retain the G-073 two-loop sequence and D's first gamma child is the collector successor. The second gamma child annihilates with X internally; its auxiliary connections carry the source principal and Y0 to the two delta children of D. Their delta-delta annihilation closes the collector successor loop and joins the source principal to Y0. If delta cleanup happens first, the intermediate gamma already has its auxiliary loop and X annihilation joins the two source endpoints. In either order, both cleanup events are required to activate the source. X can consume the incomplete intermediate and is explicitly internal, not the original G-074 external receiver. All subsequent source, release, nested receipt and final authorization circuitry is unchanged. Future packets are prewired; no runtime host graph mutations occur.

The one- and two-stage initial graphs differ from G-072 under exact indexed-port graph isomorphism (canonical rooted graph comparison); this does not establish a new computational capability beyond the G-072 contract. The fused collector realizes an alternative wiring of the same service functions.

## Exhaustive verification
Every actual active pair is explored via the original kernel. The observer tracks native births, consumed predecessors, receipt lineage, boundary principal continuation endpoints, induced role-subgraph isomorphism, persistent receipt connections and flags. The internal X splice is checked for partner identity and core restoration; Y activation requires both core and collector successors loop-coded and the local helper agents absent. The downstream external receipt receiver requires the correct native-born loop carrier and restored release role. Authorization requires receipt provenance and restored roles; subsequent input requires prior complete boundary. The original stronger separate intermediate X exposure condition is deliberately not asserted in the fused architecture.

| Exchanges | Exact paths | Audited states | Rewrites |
|---:|---:|---:|---:|
| 1 | 160 | 29 | 20 |
| 2 | 25600 | 57 | 40 |
| 4 | 655360000 | 113 | 80 |
| 8 | 429496729600000000 | 225 | 160 |
| 16 | 184467440737095516160000000000000000 | 449 | 320 |

All baseline paths strictly accepted; none bounded. Counts are memoized labeled-state path multiplicities, not independent simulations. Literal single-stage traversal independently counts 160 schedules. Native trace replay checks every hash, enabled pair, rule, birth and consumption. Six G-075 and six G-074 regression tests passed.

## Material comparison
| Architecture | Packet agents/exchange | Net consumed | Rewrites | Intermediate independent carrier boundary |
|---|---:|---:|---:|---|
| G-072 | 14 | 12 | 20 | No G-074-specific boundary |
| G-074 compact | 16 | 14 | 23 | Yes |
| G-075 fused | 14 | 12 | 20 | Fused internally |

At 16 exchanges: initial 229, peak 231, final 37; 448 born and 640 consumed, 320 fuel. Final five native role loops, 16 native receipt gammas and 16 original delta anchors. 229+448-640=37. All five persistent roles are replaced each stage. Net consumption reduction vs compact G-074 is 2/14=14.2857%; fuel reduction is 3/23=13.0435%. These comparisons are conditional on the changed intermediate boundary, not identical interface functionality.

## Counterfactuals
Two-stage source bypass: 2,818,560 terminal-only paths (premature source enabling), 1,044,000 terminal rejects, 19 node-bound events. Continuation bypass: 6,112,562 terminal rejects, 27 node-bound events. Swapped anchors: 25,600 terminal rejects, no bounds. No strict acceptances. Node-bound events represent unexplored subtrees, not failures. Single-stage wire cuts: 25 configurations, 24 disruptive (619 rejected terminal paths), one neutral (160 strict paths). Neutral cut T2-B1 terminates in a free final core principal. No bounds on cuts. Not all multi-stage cuts were audited.

## Below-12 investigation
Remove two of the six gamma helpers H,X,Z,W,G,B from the single-stage fused template, preserving the seven named delta trigger roles and marker. Enumerate maximum-cardinality matchings of all exposed endpoints (one may remain free if odd), 225 labeled configurations. First-pair execution prefilter uses 24 rewrites and fixed capacity. 96 wrong terminal shapes; 129 candidate terminal shapes (five free-principal gamma loops plus a loop-coded receipt on the correct marker). Audit the 129 survivors with 100 memo-node limit. 782,888 completed terminal-only paths and 149,895 terminal rejects; 1,459 node-bound events across 106 candidates. No strict success observed; 23 survivor audits fully explored. This is not an impossibility result: restricted rewiring, bounded search, and a fixed role-lineage contract. The larger partial-matching screen and a higher-budget run were interrupted by time limits; they are not counted as completed experiments. The final 225-case screen was completed. The fixed first-pair prefilter can reject candidates for universal correctness if it exhibits a concrete wrong terminal outcome; it does not exclude existential success under another schedule.

## Reproduction
`python g075_fusion.py` generates the results; `python -m unittest test_g075 test_g074 -v` runs the 12 tests; `python g075_verify_package.py` verifies cumulative integrity. Original kernel SHA-256 unchanged. The screen and architecture are analyst-selected; no full kernel-wide synthesis was performed.

## Next objective G-076 — Boundary-preserving collector economy
Find a protected intermediate native carrier interface at 12 or fewer net consumed agents, or demonstrate a genuinely stronger integrated function at below 12. Use compositional port contracts, native lineage, enabled-pair readiness, and systematic bounded synthesis with auditable per-candidate bounds. Keep the G-075 fused design as a distinct baseline rather than treating the eliminated interface as preserved.
