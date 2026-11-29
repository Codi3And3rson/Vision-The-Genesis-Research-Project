# Genesis Seed 0.78 — Integrated downstream economy

## Result
Negative synthesis result for the investigated eight-agent downstream packet families; a conditional structural lower bound for the isolated receipt/authorization tail is verified against the existing native graph. The G-074 protected service remains the lowest-cost verified full-boundary construction in the archive. G-075 remains an economy variant with a fused intermediate boundary. No kernel changes or runtime host graph mutations were made.

## Protocol
The five-packet preparation mechanism and its independent gamma receiver are not altered. At the downstream cut immediately following independent intermediate reception, the isolated graph has three original gamma self-loop roles (source, release, authorization), three passive successor docks, a passive delta receipt anchor, a regenerated gamma core, and a delta next-input token. Docks are external test harness placeholders for continuation endpoints, not proposed new per-stage packet agents. The core/next-input principal pair is a stopping boundary; the auditor does not execute it. Baseline downstream material is nine helpers plus the receipt anchor (ten agents). Candidate material is seven helpers plus the anchor (eight). In a full integration this would give 5 preparation + 1 intermediate receiver + 8 downstream = 14 packet agents, with two receipt agents surviving, for net 12 consumed. This is a target, not an achieved construction.

The auditor uses the immutable Universe.rewrite and exact labeled state, plus ancestry masks and receipt history. Unlike a fixed commutation-offset verifier it permits alternative native birth assignments: a born agent carries the union of the consumed parents' old-role ancestries. Successor identity is checked at the appropriate dock and must have the matching old-role ancestor. This is broader than a unique direct-parent requirement and is not proof of distinct semantic ancestry when masks merge. The original source must meet the designated delta input, release must wait for a formed native source carrier, the designated delta receiver must wait for a fully loop-coded source-derived carrier and restored release role, and original authorization must wait for reception, a native receipt and source/release restoration. At the next-input boundary, the original three roles and all packet helpers must be gone; the distinct three native loop successors and the native loop receipt must be connected to the proper indexed dock ports. The core and next-input token must be the only enabled pair; all four passive delta docks/anchors must remain unchanged apart from the intended auxiliary connection. Receipt identity must persist. Any first violated condition terminates the prefix; it is not counted as a completed terminal schedule. The exact kernel budgets are capacity 32, fuel 28, 1,000 unique states per synthesized candidate. None of these limits was reached.

## Search design
1. Exhaustive connected labeled two-helper deletion family: preserve input 10 and receiver 14; remove any two of the other seven helpers from the G-074 downstream graph, pair all exposed endpoints, retain connected graphs and enumerate all 32 gamma/delta assignments on the other five retained helpers. Deduplicate by exact labeled graph and symbols. 2,944 candidates.
2. Independent sampled trees: seven full-arity helpers, nine degree-one boundary vertices; uniformly shuffle the multiset of helper labels (twice each) as a Prüfer sequence, assign randomized port permutations and gamma/delta types, normalize the source neighbor to designated delta input 10 and its principal port, keep designated delta receiver 14 distinct. Reject duplicates and trees where the source neighbor is the receiver. Seed 7801; 12,000 accepted distinct labeled samples. This is not exhaustive enumeration nor a uniform sample of unlabeled port graphs. There are zero exact labeled overlaps with family 1.

| Family | Candidates | Audited states | Unsafe prefixes | Incorrect quiescent paths | Strict | Bounds |
|---|---:|---:|---:|---:|---:|---:|
| Reconnection | 2944 | 12711 | 8338 | 392 | 0 | 0 |
| Independent sampled trees | 12000 | 20146 | 16340 | 792 | 0 | 0 |
| Total | 14944 | 32857 | 24678 | 1184 | 0 | 0 |

Counts of paths are weighted by exact memoized labeled state DAG recurrence within each initialized candidate. All candidate decisions are conclusive for the stated observer contract. These are not all full terminal schedules, because first unsafe prefixes are pruned. No universal impossibility result follows from the sampled family.

## Structural bound
For a connected graph with L single-port interface leaves, q internal helpers, e of which are epsilon, the number of incident available ports is at most L+3q-2e. Connectedness requires at least L+q-1 edges, even after omitting self-loops already committed to the role agents. Consequently

    L+3q-2e >= 2(L+q-1)
    q >= L-2+2e.

At the receipt-ready cut, the inherited graph contains seven interface leaves: the prepared output carrier, old authorization loop, source-successor dock, authorization-successor dock, receipt anchor, core continuation and next-input endpoint. The isolated tail has five helpers (receiver, receipt trigger, receipt collector, authorization trigger, authorization collector), plus the receipt anchor. Native replay reaches this exact graph at rewrite 6 of the downstream schedule; the recorded 12-vertex graph has 11 inter-agent edges, degree 1 at every leaf and degree 3 at every helper. It is a connected tree, attaining q=5. A connected three-helper tail preserving all seven interfaces is impossible even with epsilon; q=4 is also below the bound. This is a port-count bound for this fixed cut and connected interface contract, not a theorem about all possible architectures or arbitrary disconnected external services. The full downstream graph has nine leaves, so q>=7 for a connected design (eight packet agents including anchor). At q=7 all helpers must be full-arity and all available ports matched; the graph must be a tree. The sampled tree family targets that limiting budget. This explains why moving or sharing the cut, rather than deleting tail helpers, is a promising future direction.

## Calibration and controls
The inherited isolated downstream graph has 40 strict paths (22 exact memoized states), with 14 rewrites to the enabled next-input boundary. Literal enumeration agrees and a native trace independently replays to that boundary. All 18 individual inter-agent wire cuts reject: 168 incorrect quiescent paths and 84 unsafe prefixes. No accepted damaged graph. The tail graph is recorded in the result JSON along with the calibration and cut witnesses.

Unmodified G-074 integrated baseline independently re-audited using the G-076 stricter fixed-lineage auditor:

| Exchanges | Strict paths | States | Rewrites |
|---|---:|---:|---:|
| 1 | 400 | 34 | 23 |
| 2 | 160000 | 67 | 46 |
| 4 | 25600000000 | 133 | 92 |
| 8 | 655360000000000000000 | 265 | 184 |
| 16 | 429496729600000000000000000000000000000000 | 529 | 368 |

All five roles, independent intermediate reception and G-072 native receipt format remain verified in the unmodified construction. Net material remains 14 agents per exchange; the target of 12 is not achieved with independent boundary. No new integrated candidate was available to test.

## Reproducibility and limitations
All six new tests and six inherited G-077 tests passed, including exact reruns of both new search families, labeled uniqueness and disjointness, calibration with literal enumeration, native replay, wire cuts, structural tail evidence and integrated baseline. New tests run in 5.233 s and inherited tests in 9.126 s in the laboratory. Inherited files are preserved byte-for-byte. The search retains gamma loop role representation, designated delta source input/receipt receiver, seven-helper connected tree candidates and the existing receipt-before-authorization ordering. Ancestry masks allow merged ancestry, not a direct role-specific birth proof; no successful new candidate relies on this relaxation. The independent search is sampled, and no alternative packet formats or joint cross-boundary rearrangements were investigated. The finite laboratory uses preinstalled input material; no autonomous acquisition, reproduction or independent intelligence is established.

## Next objective — G-079: cross-boundary resource sharing
Investigate whether the receipt, readiness and subsequent-input activation can share native material across the existing decomposition cuts without sacrificing the observable intermediate reception event. Derive an explicit interface contract, compare with the G-074 exact boundary, and test both role lineage and receipt provenance under all schedules. Treat the isolated tail bound as conditional, not universal. Target <=12 net consumed agents while preserving the original observable boundary and the five roles.
