# Genesis G-073 — Regenerative collector interface

## Verdict
Partial positive local synthesis, full G-073 acceptance not achieved. The G-072 five-role service is unchanged; no end-to-end material reduction or operational collector reuse is claimed. The original kernel is unchanged. All initial graph changes are confined to construction; running graphs evolve only via native rewrites.

## Method
`g073_collectors.py` enumerates port matchings for two persistent gamma loops, an initial delta token, either one or two helper agents of gamma/delta type, and respectively two or three fixed delta anchors. It excludes anchor-to-anchor initial edges, requires each anchor auxiliary 1 connected, connected initial graphs and exactly one initial active pair (1,3). It does not quotient labeled configurations by graph isomorphism. Capacity 24, initial fuel 20, observer population bound 20. The packet count excludes the two persistent roles and anchors. All candidates receive a deterministic first-active-pair screen. The entire 56-candidate two-packet family and all 288 positive three-packet screen candidates are then explored under every enabled rewrite order. Three-packet negative screen cases are not exhaustively audited. The acceptance predicate for the two-packet family is two free-principal native loops and a new anchor-to-anchor connection; for the three-packet family it is three distinct native loops attached by principal to the labeled anchors' auxiliary 1 ports. These are different receipt encodings; the latter matches G-072's loop-on-delta shape. The local experiment does not claim role reuse across successive packets.

## Results
| Packet helpers | Screened | Terminal witnesses | All-schedule passive witnesses | All-schedule active witnesses |
|---|---:|---:|---:|---:|
| gamma | 28 | 0 | 0 | 0 |
| delta | 28 | 0 | 0 | 0 |
| gamma/gamma | 1392 | 0 | 0 | 0 |
| gamma/delta | 1392 | 24 | 8 | 0 |
| delta/gamma | 1392 | 24 | 8 | 0 |
| delta/delta | 1392 | 240 | 0 | 0 |
| Total | 5624 | 288 | 16 | 0 |

All deterministic screens terminate; no screen bounds. The two-packet exhaustive audit rejects all 160 terminal paths (504 traversal nodes). The positive three-packet witnesses give 448 strict passive paths and 6464 terminal-only paths (23,328 traversal nodes); no strict active paths or bounded branches. Local strictness requires the receipt to be fully formed only once both labeled loops are ready, no preexisting receipt, and no second-role interaction enabled before the first is ready. Active strictness additionally rejects a gamma principal at the receipt anchor before the receipt and both roles are ready. These are local observer criteria, not the G-072 end-to-end contract.

## Exact witness
Agents 1,2 gamma loops; 3 delta, 4 gamma, 5 delta packet; 6,7,8 delta anchors. Initial wires (agent,port):
```
(1,0)-(3,0)
(1,1)-(1,2)
(2,0)-(4,1)
(2,1)-(2,2)
(3,1)-(4,0)
(3,2)-(6,1)
(4,2)-(5,0)
(5,1)-(7,1)
(5,2)-(8,1)
```
One native trace: (1,3) gamma-delta; (4,11) gamma-gamma; (9,10) delta-delta; (2,5) gamma-delta; (13,14) delta-delta. The two cleanup interactions after first commutation may exchange order. Two terminal paths both yield original roles replaced by gamma 12 and 15, receipt gamma 16; all three have aux self-loops. Their principal connections end at anchors 6,7,8 respectively. The induced two-role port graph is isomorphic to the initial one with map {1:12,2:15}. External connections change to the labeled passive anchors; there is no regenerated next-packet interface. The old gamma roles and all three packet agents are gone. Two commutations create 8 agents, five total rewrites consume 10 agents; total population 8 -> peak 10 -> final 6, net -2. The final six consist of three initial anchors and three native-born gamma loops. This accounting is local and cannot be compared as a replacement for the full G-072 packet.

## Counterfactuals
Nine single initial wire cuts of the exact witness give 15 terminal rejects, no accepts or bounds. Replace the receipt anchor auxiliary connection with its principal at initialization: both possible execution prefixes enable an actual receiver pair (8,16) immediately after the second commutation (tick 4), while gamma 16 is not loop-coded and the collector successor is not ready. The fifth rewrite would close both loops, but the receiver can already act. The active probe stops at first receiver enabling, so no claims are made about later terminal outcomes. All witness audits also report zero active-safe paths using the passive endpoint exposure predicate.

## Inherited end-to-end baseline
G-072's unchanged baseline was re-audited at n=1,2,4,16. Strict path counts 160, 25600, 655360000 and 184467440737095516160000000000000000; memoized states 29,57,113,449; native rewrites 20,40,80,320. These are inherited architecture results and not evidence of integrated collector regeneration. It still consumes 12 agents net per exchange, requires 14 preinstalled agents per exchange, and has five regenerative roles. G-073 adds no new integrated role.

## Reproduction
`python -m unittest test_g073 -v` (5 tests); `python g073_collectors.py` regenerates the full synthesis results. The test suite re-audits all 56 small candidates, all 288 witnesses, the selected trace, nine cuts, active receiver probe and inherited baseline at four lengths. Full negative three-packet screen is not repeated by unit tests. `python g073_verify_package.py` verifies every file and inherited manifest hash. Results JSON retains initial states, counts, witness traces and control evidence.

## Next objective G-074 — Causally gated renewable collector
Investigate a native delivery barrier that delays principal-to-principal exposure until both regenerated loops and the receipt are complete. Establish a repeated collector input interface, integrate into G-072, and compare total external support cost at unchanged functionality. If a barrier consumes as much support as it saves, report that explicitly. No assertion of autonomous reproduction or intelligence.
