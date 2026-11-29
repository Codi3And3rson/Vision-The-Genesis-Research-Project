# Genesis 0.71 — G-071: Regenerative final authorization and native receipt provenance

## Result and scope

Positive finite five-role regeneration, not complete environmental regeneration. The G-070 manifest verified 774 files (766 inherited entries), including the unchanged founding kernel SHA-256 `67ae1afcbac32ca8d6422c95c331dfda5bba367cda8d6d4cfd2b85b9cec1ace2`. The G-071 experiment preserves the G-070 full-receipt contract and adds a fifth persistent role, final authorization. Separate release records remain absent as in G-070. The construction is analyst-designed. All graph creation and counterfactual alterations occur before execution; the only runtime graph operation is the existing native rewrite. The scheduler enumerates enabled pairs, never enforces the intended ordering.

## Construction

`g071_authorization.py` derives the initialized G-070 full-receipt graph, adds one gamma agent with a self-loop between its auxiliary ports, and two support agents per stage: a delta authorization trigger T and gamma authorization collector C. Each existing receipt pair F,G originally spliced the current core's continuation to the subsequent input while connecting two record markers. The new construction redirects F auxiliary 1 to the authorization role's principal port (or the previous stage's T auxiliary 2); G auxiliary 2 connects to T principal. The old continuation from F auxiliary 1 instead connects to C auxiliary 1, and the next input from G auxiliary 2 instead connects to C auxiliary 2. T auxiliary 1 connects to C principal. The final stage leaves the corresponding outgoing continuation ports free. F,G still create the original independent receipt by a native gamma-gamma annihilation. Their annihilation arms the authorization role and trigger. Gamma-delta commutation replaces this role with a newborn gamma at the T auxiliary 2 continuation and creates a transient gamma at C principal. Annihilation of the two newborn deltas restores gamma auxiliary loops; annihilation of the transient gamma with C establishes the next input connection only when both cleanups have occurred. Neither cleanup order is privileged. The next input cannot become enabled until receipt creation and all five role reconstructions are complete.

The five role loops are a disconnected induced subgraph at boundaries; their indexed principal connections to the next packet are checked separately. This is role-relative structural equivalence, not a connected self-sufficient organism. All future input, collectors, triggers and receipt pairs/markers are present at initialization; no future role agents are supplied. The receipt is a newly created wire between pre-existing marker agents, not a newly generated pair of marker agents. No independent separate release record is added.

## Method

Explore every enabled native pair, with memoization keyed by the exact labeled kernel state digest, role histories, output history, persistent causal violations, receipt provenance, and completed boundaries. This enumerates schedules by dynamic programming, not individual trials. Track birth IDs only from native gamma-delta rewrites. On every visited state check which interactions are enabled (not only which executes), including readiness before source activation, clean output before release, regenerated release gate before reception, receipt after restoration of the preceding four roles, authorization only after native receipt, and next input only after all five roles restore. Record a receipt only if its previously absent wire first appears during the designated finish-pair annihilation; any pre-existing, incorrectly produced or missing wire is a violation. At the first complete stage boundary, verify the indexed role-preserving graph mapping, all predecessors consumed, all successors native-born, principal continuation endpoints correct, and receipt present. At quiescence check only the five final role loops and independent receipt markers remain. Bound counts are distinct from rejection. The per-audit node ceiling is 50,000 memoized states, with capacity 20n+20 and fuel 20n+10. No reported branch was bounded. Representative traces store before/after state digests, actual pairs, rules and material changes.

## Baseline results

| Exchanges | Rewrites | Strict paths | Unique states | Peak agents |
|---:|---:|---:|---:|---:|
|1|19|64|26|23|
|2|38|4096|51|39|
|3|57|262144|76|55|
|4|76|16777216|101|71|
|8|152|281474976710656|201|135|
|16|304|79228162514264337593543950336|401|263|

The verified finite family has six commutations, two cleanup interactions per commutation, and one receipt-pair annihilation per exchange. The audited phase structure yields 64^n schedules, 19n steps, and 25n+1 memoized states for the tested n. Independent literal, non-memoized traversal checks each phase's complete enabled pair set for n=1 and n=2, verifies the exact native birth identifiers and receipt transitions, and counts 64 and 4096 paths. This is not a demonstration of indefinite self-maintenance or arbitrary input compatibility.

## Controls

All controls are separate initialized worlds of two exchanges. No runtime mutations outside rewrites.

| Control | Correct terminal graph but rejected causal/provenance contract | Strict paths |
|---|---:|---:|
| Prewired receipt (marker wire connected at initialization, finish marker connections removed) |4096|0|
| Authorization bypass (collector auxiliaries spliced at initialization) |854014142304|0|
| Receipt bypass (finish pair authorization endpoints spliced at initialization) |401632224768|0|

The prewired control demonstrates that terminal marker topology alone does not verify receipt provenance. Both bypasses admit early interactions despite terminal restoration. All 49 individual wire deletions in the two-stage world were tested: 48 disruptive configurations yielded 32,875 terminal-rejected paths in total; cut index 45 (zero-based, final token aux2 to final authorization collector aux1, [[19,2],[37,1]]) yielded 4,096 strict paths because this continuation terminates as a free port. No other cut was accepted. These findings concern this specific finite architecture, not a general impossibility result.

## Material balance and comparable functionality

G-071 retains the independent receipt contract of G-070's full receipt variant. Relative to that variant it adds one persistent role, two packet agents, three rewrites and two net consumed agents per exchange. G-070 economy removes persistent receipts and therefore is not an equal-functionality comparison.

| Metric | G-070 full receipt | G-071 |
|---|---:|---:|
|Persistent roles|4|5|
|Initial packet agents per exchange|14|16|
|Native births per exchange|20|24|
|Native consumptions per exchange|32|38|
|Net consumed agents per exchange|12|14|
|Rewrites per exchange|16|19|
|Independent receipts per exchange|1|1|
|Separate release record|No|No|

For n=16: initial population 261, peak 263, native births 384, native consumptions 608, final population 37 (five successor gamma loops and 32 original receipt marker agents), fuel consumed 304. Balance: 261+384-608=37. The parity invariant is preserved. Net material consumption increases by 16.67% relative to the comparable G-070 variant. Five-role restoration is a structural milestone, not material economy. No evidence of autonomous resource acquisition, self-reproduction, learning, consciousness, or independent intelligence is claimed.

## Verification and reproduction

Run `python g071_authorization.py` to reproduce the results, `python -m unittest -v test_g071 test_g070` to run the twelve new and inherited tests, and `python g071_verify_package.py` for archive integrity after extraction (do not regenerate the archived test log; its timing is nondeterministic). The tests reproduce all baseline and counterfactual counts, independently replay representative traces, check stage boundary graph mappings and native receipt provenance, verify material balances, and enumerate small schedules literally. The archive is cumulative; no inherited source files are modified.

## Next objective — G-072: Regenerative packet economy

Maintain all five roles and native receipt provenance while reducing the sixteen per-stage input/support agents and fourteen net consumed agents. Investigate combining the receipt and authorization mechanisms, or making collectors persistent without introducing a comparable number of new consumables. Test equivalent functionality, exact phase boundaries, all enabled schedules, receipt provenance, and material balance. Treat a record-free control separately. The five-role architecture is still dependent on preassembled input packets; autonomous resource acquisition and complete environmental regeneration are open problems.
