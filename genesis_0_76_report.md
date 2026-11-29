# Genesis 0.76 — G-076: Boundary-preserving collector economy

## Result: bounded-family negative; objective not achieved
G-074's separate intermediate communication boundary remains verified at 14 net agents consumed per exchange. G-075 consumes 12, but fuses the intermediate boundary into the internal activation path. G-076 searched for a 12-agent net architecture with the original G-074 boundary, all five native-born role successors, and G-072 receipt provenance. No candidate satisfied the contract in either of the two exhaustively audited rewiring families (8,180 distinct labeled initial graphs). This is a negative synthesis result, not a universal lower bound. No new successful service topology is claimed.

## Exact contract
The G-074 integrated compact topology is the parent. Retain original gamma loops C, K, S, R, A (core, collector, source, release, authorization), all eight delta interaction triggers t,d,a,y,e,rec,rc,at, distinct gamma receiver x, and delta anchor m. Original roles are consumed, with the exact native successors inherited from G-074: core=t+3, collector=d+2, source=rec+3, release=e+3, authorization=at+3, where the base is the first birth ID of the named commutation. The adapter a+3 must be a native-born gamma loop, paired with x only after both local roles regenerate and the intermediate carrier is complete. Source y may not become enabled until x has actually interacted. Receipt rc+3 is a native-born gamma loop attached at its principal to m1; m0/m2 free. The designated delta-pair cleanup must create the receipt, not initialization or an unrelated rewrite. Every receipt must persist. Authorization and subsequent input are causally gated. Each completed exchange checks exact role topology, predecessor removal, next principal continuations and final population. Independent release records remain omitted, as in G-074. The auditor is an observer; no runtime graph edits, rule changes, or scheduling filters are used on the successful baseline.

## Synthesis design and bounds
Family 1: delete any pair of the six consumable gamma helpers h,j,z,w,g,b, keeping receiver x. Enumerate all partial matchings (including leaving exposed ports free) of the remaining endpoints of removed wires. Ten pairs have six exposed ports (76 partial matchings each); five pairs involving terminal helper b have five exposed ports (26 partial matchings each). Total 890 labeled graphs. Family 2: delete the same pair plus one retained non-self-loop wire incident to an agent owning an exposed port. For each of 81 eligible helper-pair/wire choices, enumerate all maximum-cardinality matchings of the exposed endpoints (105 each, including one free endpoint if odd). Deduplicate by exact labeled topology and remove family-1 duplicates, leaving 7,290 additional graphs. No changes to surviving agent types, other wires, or exact role lineage. Single-stage candidate graphs have 19 agents (5 roles + 14 packet agents). A successful terminal graph would have 7, hence net consumption 12. Multi-stage synthesis, arbitrary other wirings, alternative birth assignments, changed symbols and independently designed modules are outside the search scope. Each audit uses capacity 44, fuel 40, at most 2,000 new labeled-state/history visits per candidate. None of these bounds was reached.

## Audit semantics
The new strict-prefix auditor independently implements the G-074 role/port/provenance contract, also explicitly requiring that x has actually interacted before source activation. It checks ALL currently enabled active pairs before taking any next step. Once a prefix violates a safety predicate, all extensions of that prefix are invalid for the strict contract: count the first violating prefix and stop expanding that branch. This is a complete decision for strict acceptance within the tested finite search, not exhaustive enumeration of all damaged terminal outcomes. Terminal rejects are completed quiescent paths that do not satisfy the contract. Prefix and terminal path counts count exact labeled paths with multiplicity via memoization. State visits are unique within an audit under full labeled graph, next ID, tick, fuel and birth/receipt/boundary history; totals across configurations can include identical states. Reason diagnostics count distinct visited violation events, not path multiplicities. No numeric state hashes are relied on for memoization. The recorded representative baseline paths are independently replayed against the original kernel. Only the initialization is varied in controls.

| Family | Distinct graphs | State visits | First unsafe prefixes | Rejected quiescent paths | Strict paths | Bound events |
|---|---:|---:|---:|---:|---:|---:|
| Two-helper deletion, all partial reconnections | 890 | 6,418 | 4,332 | 6,975 | 0 | 0 |
| One extra neighboring wire, max-cardinality reconnections | 7,290 | 33,896 | 39,842 | 31,682 | 0 | 0 |
| Total | 8,180 | 40,314 | 44,174 | 38,657 | 0 | 0 |

6,883 configurations ended exclusively in unsafe-prefix rejection; 1,143 only in quiescent rejection; 154 in both. These counts are not a claim about any other topology family or a statistical sample. In particular, they do not show that 14 is the global minimum or that alternative role lineage cannot achieve 12 or less.

## Protected baseline and controls
| Exchanges | Strict orders | States | Rewrites per order |
|---:|---:|---:|---:|
| 1 | 400 | 34 | 23 |
| 2 | 160000 | 67 | 46 |
| 4 | 25600000000 | 133 | 92 |
| 8 | 655360000000000000000 | 265 | 184 |
| 16 | 429496729600000000000000000000000000000000 | 529 | 368 |

All baseline orders pass with no unsafe, rejected, or bounded paths. These are exact finite path counts, not individual experiments. Two-exchange release bypass: 4 first unsafe prefixes (receiver before ready); continuation bypass: 1 (input before boundary); swapped anchors: 200 (wrong receipt birth). No strict or bounded control path. All 28 single-stage wire cuts tested: 27 disruptive, producing 922 quiescent rejected paths and 205 unsafe prefixes; one neutral (index 22, final free-port continuation), with 400 strict paths. No bound events. These prefix counts are intentionally not comparable to G-074's full-terminal counterfactual counts.

## Accounting and comparison
| Design | Roles | Packet agents | Net consumed | Rewrites | Separate protected intermediate receiver | Native-born receipt |
|---|---:|---:|---:|---:|---|---|
| G-074 compact | 5 | 16 | 14 | 23 | yes | yes |
| G-075 fused | 5 | 14 | 12 | 20 | no | yes |
| G-076 candidate target | 5 | 14 | 12 | not established | required | required |

For sixteen verified G-074 exchanges: 261 initial, 263 peak, 512 born, 736 consumed, 37 final = five regenerated loops and 16 native-born receipts plus 16 original anchors. 368 fuel used. No new economy claim. All packet material remains preinstalled; no autonomy, indefinite maintenance or intelligence is shown.

## Reproduction and integrity
Run `python g076_boundary.py`, then `python -m unittest test_g076 test_g075 -v`. Six new and six inherited tests passed; the complete 8,180-candidate screen was rerun, with exact per-graph counts compared; duplicate check, literal one-stage enumeration (400 schedules), two-stage parent comparison, controls, cuts, and native trace replay passed. `g076_verify_package.py` verifies cumulative manifest hashes and immutable kernel. Source is in `g076_boundary.py`; data in `g076_results.json` (full first-family outcomes, compact second-family outcomes, baseline and control witnesses). Inherited code is preserved byte-for-byte. A failed attempt to launch a streamed container command did not execute; the direct run completed. No external literature novelty claim.

## Next objective — G-077: Independent boundary-module synthesis
Instead of further deleting helpers from the fixed G-074 architecture, synthesize a smaller module from first principles. Permit alternative agent symbols and native birth assignments, with explicit role-preserving boundary mapping. Retain two native-renewed gamma roles, a separately receivable completed gamma carrier and the same downstream source-enabling semantics; require strict readiness over all enabled orders, then compose into the five-role service and preserve G-072 receipt provenance. Seek an integrated budget of at most 12 net agents. Separate proof of a local interface from integration and cost. Test single and repeated exchanges, active-receiver controls and wire deletion. Record all bounds and do not infer a global impossibility from fixed-family failures.
