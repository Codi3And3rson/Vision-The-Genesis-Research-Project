# Genesis 0.74 — G-074: Causally gated renewable collector

## Result
Partial acceptance: the G-073 two-loop motif has a protected active-output interface and supports repeated native replacement. The integrated service retains five principal roles (the local collector replaces the original initial-readiness role), the G-072 gamma-loop/delta-anchor receipt, and strict causal readiness. Material economy is not improved over G-072: the compact integrated design consumes 14 rather than 12 agents per exchange. No additional sixth persistent role is claimed. All future input/support packets are prewired. This is not autonomous reproduction or indefinite operation.

## Construction
The G-073 witness contains gamma core C and collector K, both with auxiliary self-loops. The three-agent packet consists of delta T, gamma H, delta D. C0-T0, T1-H0, H1-K0, H2-D0. T2 is the core successor continuation and D1 is the collector successor continuation. D2 originally exposed the incomplete receipt. In G-074 D2 instead connects to internal adapter delta A0. A1 connects to gamma cleaner J0. In the compact design A2 connects to J1 and J2 connects to external receiver X0. In the larger relay design A2 connects to gamma relay L1, J1 to L0, J2 to gamma relay R0, R2 to X0; remaining relay auxiliaries are free. X cannot be enabled until both adapter cleanup paths have completed, including the delta annihilation dependent on the prior collector commutation cleanup. The adapter may itself interact before the intermediate carrier is complete; it is internal, not the protected external receiver. No host scheduling restrictions are used.

Local standalone X is delta, X1 connects to gamma cleaner B0, X2 to the delta receipt marker M1. B1 connects to T2, and B2 connects to the following packet T0 (or free at final boundary). The collector continuation D1 connects to the next H1, or free. This makes successive packet activation depend on native receipt completion. The original collector identity is consumed each exchange, and the exact native replacement role is the first gamma child of the D commutation. The core role is the second gamma child of T. The independent receipt is the second gamma child of X, attached by its principal to M1; M0 and M2 remain free. The initial marker is not native-born.

Integrated X is gamma and its aux endpoints link the source loop and the source delta trigger; the safe output's annihilation with X activates the source. The rest of the G-072 source/release/receipt/final authorization architecture remains, with the G-073 collector replacing the initial readiness role. T2 reaches the final authorization collector B1; B2 reaches the next T0. Source, release and authorization successors use the prior G-072 continuation pattern. See exact world construction in g074_gated.py and archived initial graphs in g074_results.json.

## Exhaustive baseline
Exact labeled-state memoization includes full kernel state, birth events, receipt lineage, boundaries and accumulated readiness flags. Every active pair is explored; no scheduling filter. The auditor checks before execution that enabled packet input follows the preceding completed boundary, collector activation follows core restoration, external receiver is paired with the correct loop-coded adapter child and both roles are restored, and integrated downstream readiness is satisfied. Receipt formation must be the designated delta-pair annihilation with the correct native child, absent before creation and preserved afterward. Every boundary checks role-preserving symbol/port isomorphism of the induced loop subgraph, explicit principal continuation endpoints and predecessor consumption. Terminal validation checks exact population and persistent receipts. Isomorphism is of the role subgraph, not the full external environment.

| Exchanges | Local paths | Integrated paths | Local / integrated states |
|---:|---:|---:|---:|
| 1 | 20 | 400 | 17 / 34 |
| 2 | 400 | 160000 | 33 / 67 |
| 4 | 160000 | 25600000000 | 65 / 133 |
| 8 | 25600000000 | 655360000000000000000 | 129 / 265 |
| 16 | 655360000000000000000 | 429496729600000000000000000000000000000000 | 257 / 529 |

No premature or bounded baseline branches. Local 11 rewrites/exchange; integrated 23. Path counts are exact through the finite explored graphs, not independent trials. Larger relay variant has the same path counts at 1,2,16 exchanges, with one more rewrite and two more packet agents per exchange. Literal non-memoized enumeration verifies 400 paths for two local exchanges and 400 for one integrated exchange.

## Resource accounting (16 exchanges)
| Design | Packet agents/exchange | Net consumed/exchange | Initial | Peak | Final | Born | Consumed | Rewrites |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Local relay | 10 | 8 | 162 | 164 | 34 | 256 | 384 | 192 |
| Local compact | 8 | 6 | 130 | 132 | 34 | 256 | 352 | 176 |
| Integrated relay | 18 | 16 | 293 | 295 | 37 | 512 | 768 | 384 |
| Integrated compact | 16 | 14 | 261 | 263 | 37 | 512 | 736 | 368 |
| G-072 inherited | 14 | 12 | 229 | 231 | 37 | 448 | 640 | 320 |

The compact barrier removes two relays and one annihilation per exchange at equivalent audited functionality versus the relay design. Integrated compact costs two additional consumable agents and three extra rewrites versus G-072. Local cost is not comparable to the complete service because it has only two roles. The local collector itself is renewable, but packet helpers/adapter/cleaner remain consumable. The integrated role count remains five, not six. Independent release records remain omitted, as in G-072. Kernel fuel is finite.

## Controls
Two-exchange compact local release bypass: 9320 terminal-only paths, all flagged premature external receiver. Integrated release bypass: 6496000 terminal-only paths, all rejected. Two-exchange continuation bypass local: 14346202 terminal rejects, 120 terminal-only, 17 node-bound events; integrated: 130283077 terminal rejects, 43 node-bound events. Bound events are unresolved unexplored subtrees, not complete paths. Two-exchange swapped anchors: 400 local, 160000 integrated terminal rejects. No strict accepted control paths. Individual wire cuts: 24 two-stage local configurations, 23 disruptive (1705 rejected paths), one neutral (400 strict); 28 single-stage integrated configurations, 27 disruptive (1555 rejected paths), one neutral (400 strict). Both neutral cuts are final free-port continuation links. The full two-stage integrated wire deletion space was not tested.

## Reproduction
Run `python -c 'from g074_gated import experiment;experiment()'` then `python -m unittest test_g074 test_g073 -v`. All 11 tests passed, including archived traces replayed using the original kernel. Initial candidate local auditor marked boundaries too early when cleaner removal preceded the last delta cleanup; corrected the boundary trigger to require both cleanup deltas gone, retaining actual enabled-pair readiness checks. No rewrite rules were changed. Kernel SHA-256 unchanged. All graphs built at initialization; runtime changes only Universe.rewrite. Chosen architecture and finite horizons were analyst-selected, not an exhaustive search of all possible barriers.

## Next objective G-075 — Fused collector and output protection
Reduce integrated material to at most 12 net agents per exchange (then investigate below 12), while retaining the native-born G-072 receipt, the G-074 safe active-output boundary and all five roles. Seek an internal join that combines collector restoration and output preparation without the separately supplied adapter/receiver overhead; consider alternative symbolic forms and prove causal readiness on all reachable states. Retain negative controls and quantify any changes of interface. No claim of autonomous self-sufficiency until future packet/support acquisition is demonstrated.
