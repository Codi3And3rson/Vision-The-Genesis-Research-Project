# Genesis Seed 0.81 — G-081: protected alternative-encoding handoff

## Status
Partial structural result; no protected alternative-encoding handoff or integrated economy improvement. The delta role regenerates in a finite direct chain, but subsequent input is enabled prematurely. All graph construction occurs at initialization; only original kernel rewrites modify graphs during execution. G-074 remains the complete protected five-role baseline.

## Direct serial delta regeneration
One original delta agent has its two auxiliary ports connected. Each stage contains a gamma trigger t and a self-looped delta cleaner c. Initially core:0–t[0]:0; for every stage t:1–c:0, c:1–c:2. For consecutive stages t[i]:2–t[i+1]:0; the last t:2 is free. Native mixed commutation produces deltas p/q and gammas r/s. p meets c on principals; r/s meet on principals. Their annihilations restore q's auxiliary self-loop. But q's principal meets the next gamma trigger immediately on birth. The next trigger is thus enabled while q remains incomplete. Both native cleanup orders are allowed, and all active pairs are explored. The direct chain has no independent gamma output or receipt. The observer checks the exact birth IDs and old cleanup agents at input enablement, records violations monotonically, and checks the final indexed self-loop via explicit graph isomorphism. Terminal success is not strict success.

| Exchanges | Completed strict paths | Terminal-only paths | Unique states | Peak agents |
|---:|---:|---:|---:|---:|
|1|2|0|5|5|
|2|0|18|15|9|
|3|0|280|40|13|
|4|0|6090|95|17|
|5|0|169120|210|21|
|8|0|10300866450|1875|33|

All counts are exact memoized path multiplicities, not individual simulations. Literal enumeration independently checks n=1,2,3. The eight-stage chain starts with 17 agents, creates 32 and consumes 48 through 24 rewrites, leaving one native delta loop: 17+32-48=1. Net consumption 2 per exchange is only for this weaker chain (no protected handoff, carrier, independent receipt or five-role contract). It is not comparable to the G-074 integrated budget. Capacity and fuel were sufficient for all these chain audits.

## Independent handoff synthesis
Single-delta local contract: initial delta loop with gamma principal trigger, passive delta successor dock, independent gamma receiver with two distinct passive delta markers. At receiver enablement, require a native-born delta self-loop at the dock, a different native-born gamma self-loop at the receiver principal, all preparation material consumed, and only the receiver pair enabled. The actual receiver annihilation must establish the marker connection, with exact final role isomorphism and no remaining material except fixtures and successor. This local receipt is a marker join, not the full G-072 native-born receipt format; a candidate would require further integration. No scheduler selects interactions. All unsafe prefixes are rejected immediately; bounded branches are explicitly unknown. Exact labeled state and reception flag are memoized.

Three-packet family exhaustively enumerates all partial matchings of the remaining ports for all nine ordered gamma/delta/epsilon choices of the two additional packet agents. The gamma trigger and delta loop are fixed, the two boundary ports must be attached, and the full graph must be connected. Counts are labeled configurations, not isomorphism classes. Five-packet family samples 4,000 distinct connected labeled full matchings with exactly one initially active pair, seed 8101. Seven-packet family samples 3,000 connected labeled full matchings with exactly one initially active pair and both trigger auxiliary ports connected to the principals of separate gamma helpers, forcing a nested-commutation opportunity, seed 8102. Local capacity 24 and fuel 20, node budgets 250 for 3/5 packets and 200 for 7 packets. The two-role family uses the original G-074 five-helper preparation graph, all three alternative ordered role symbol pairs, all 32 ordered gamma/delta helper assignments and 26 choices of either no port permutation or one helper's nonidentity port permutation. Capacity 24, fuel 20, node budget 250; inherited G-080 two-role auditor (two passive successor docks, one active gamma receiver, both roles completely reconstructed and preparation cleared before receiver enablement).

| Family | Configurations | States | Definite rejection | Inconclusive |
|---|---:|---:|---:|---:|
|3 packet|6768|22736|6768|0|
|5 packet sampled|4000|27112|3983|17|
|7 packet nested sampled|3000|174760|2980|20|
|2-role five-helper variants|2496|42468|2496|0|
|Total|16264|267076|16227|37|

No strict path, let alone all-schedule witness, was found. Counts distinguish different contract families. 1,381,730 unsafe prefixes (single-role unsafe plus two-role unsafe_prefix), 1,655,314 incorrect quiescent paths, 514,645 capacity-bound choices, 1,433,144 fuel-bound outcomes, 3,399 node-bound events (path-multiplicity counts, not distinct configurations). A candidate with any definite counterexample is rejected even if another branch hits a bound. 37 candidates have no definite counterexample and are inconclusive. The three-packet and two-role families have conclusive rejections for all tested configurations, not necessarily full exploration of every branch. There is no universal impossibility claim.

## Calibration and preservation
G-080 passive delta probe has two successful cleanup orders; active receiver probe exposes incomplete successor immediately after first rewrite. The G-074 local positive control passes all 10 literal orders using the same two-role audit. The unchanged integrated G-074 service passes all 400^n strict paths for n=1,2,4,8,16 (34,67,133,265,529 memoized states). At n=16: 261 initial, 263 peak, 37 final, 368 rewrites, five regenerated roles and 16 native-born receipts. Integrated net consumption remains 14 per exchange. No new alternative role was integrated.

## Reproduce
`python -m unittest -v test_g081 test_g080` (12 tests, including full three-packet and two-role search reruns, stratified replay of sampled families, chain literal enumeration and trace replay, inherited baseline and G-080 regression checks). Full search regeneration: `python g081_handoff.py 3`, `python g081_handoff.py 5 4000`, `python g081_structured.py`, `python g081_two_role.py`, `python g081_results.py`. Exact candidates and counts in the four search JSONs. `g081_results.json` contains chain traces, summaries and inherited calibration. The seven-packet generator intentionally fixes the first three gamma helpers, not an exhaustive seven-packet search. The sampled results and resource bounds cannot rule out larger or different structures. Native material remains preinstalled. No autonomous acquisition, reproduction or intelligence claim.

## Next objective — G-082: completion-coupled delta topology
Search specifically for a final native annihilation that simultaneously closes a delta successor's auxiliary self-loop and enables a separate gamma carrier or subsequent trigger, rather than broad random rewiring. Invert native annihilation from a specified protected output state, enumerate predecessors, then forward-verify every enabled order. Compare with the direct chain and the inherited protected control. Keep passive-receipt shape and active-output delivery separate; integrate only if the full contract is met.
