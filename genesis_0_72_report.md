# Genesis 0.72 — G-072: Regenerative packet economy

## Result and scope

Positive material-economy result for the five-role, one-receipt functional contract, with a changed receipt encoding. The original G-071 package verified 782 file hashes and its six tests passed separately. The founding kernel remains unchanged. G-072 uses 14 preinstalled agents and consumes 12 net agents per exchange instead of G-071's 16 and 14, respectively. All five roles, strict causal readiness, and one independent persistent receipt per exchange are preserved. A G-071 receipt is an auxiliary-to-auxiliary wire between two original marker agents. G-072 uses a native-born gamma loop with its principal attached to the auxiliary port 1 of an original delta anchor. The two record formats are not graph-isomorphic; interoperability with a downstream G-071 record consumer is not demonstrated. Neither design provides separate release records. No runtime host graph edits occur. All input material and remaining collectors are initialized in advance.

## Construction

The first four interaction phases inherit G-071's four regenerated loops and output preparation. The output is received by a delta receiver. Commutation births two deltas and two gammas: the second gamma is the successor output-source role, and the first gamma enters a nested commutation with a delta receipt trigger. Unlike the G-071 design, no separate finish gamma pair is used. The receipt trigger's first auxiliary connects to a gamma collector principal; its second auxiliary connects to the independent delta receipt anchor's auxiliary 1. The nested commutation generates two new deltas and two gammas. The first nested gamma meets the collector; the second is the native-born receipt agent. The outer delta annihilation connects the inner delta principal ports, so the inner delta annihilation cannot execute before the outer source's loop is restored. The inner delta annihilation closes the receipt agent's auxiliary loop. The nested gamma-collector annihilation and the inner delta annihilation together join the final authorization role's principal to the authorization token. Both possible cleanup orders enforce that the completed receipt exists before authorization is enabled. Final authorization regenerates its gamma loop and activates the next input only after its two cleanups complete. The receipt is a disconnected two-agent component with no active pair and is preserved through subsequent stages. The four earlier regenerated roles and final authorization retain the G-071 indexed gamma-loop interface. Their principal continuation connections are separately verified at each boundary.

## Exhaustive method and results

`g072_economy.py` explores all active pairs, memoizing by exact labeled state digest, role and output histories, receipt birth history, persistent causal violations, receipt provenance, and completed boundaries. Every active input, readiness, source, release, receiver and authorization pair is audited before execution. Receipt preparation is permitted to overlap source cleanup, but completed receipt formation requires the outer source loop and all four preceding role loops restored; authorization requires a native receipt. The receipt must be absent initially, born from the designated nested commutation, attached to its own anchor, first acquire its loop at the specified inner delta annihilation, and remain intact afterwards. At boundaries check every successor is native-born, predecessor agents are gone, role-preserving induced graph isomorphism and indexed continuation endpoints hold, and receipt provenance is present. Terminal acceptance requires only five regenerated loops and all distinct anchored receipts. The scheduler never selects only desired pairs. Runtime graph operations are solely kernel rewrites.

| Exchanges | Rewrites | Strict paths | Unique memoized states | Peak agents |
|---:|---:|---:|---:|---:|
|1|20|160|29|21|
|2|40|25600|57|35|
|3|60|4096000|85|49|
|4|80|655360000|113|63|
|8|160|429496729600000000|225|119|
|16|320|184467440737095516160000000000000000|449|231|

For each exchange, the first four commutation phases each have two independent cleanup orders. After outer receipt commutation, let D be outer delta annihilation, N nested receipt commutation, I inner delta annihilation, and C nested gamma-collector annihilation. I requires D and N; C requires N. Their five linear extensions are D N I C, D N C I, N D I C, N D C I, N C D I. Authorization follows I and C and has two independent cleanup orders. Thus the phase structure has 2^4 * 5 * 2 = 160 orders per stage. The finite tested family has 160^n schedules and 20n rewrites; all baseline paths accepted with no bounds. The 449-state audit counts schedules by dynamic programming, not individual trials. An independent literal DAG-based traversal validates every enabled pair in the one-stage construction. A separate literal two-stage audit completed 25,600 paths successfully in the extended run.

## Counterfactuals

All controls are separately initialized worlds. The initial unbounded-to-50,000-state counterfactual experiment timed out; the final experiment uses a 2,000 memoized-state threshold for controls, with an allowance for recursion already in flight (actual memo sizes may slightly exceed the threshold). The baseline uses 50,000. Capacity 18n+20, fuel 24n+10. Bound counts are reported as unresolved search-prefix encounters, not full terminal schedules.

| Control | Rejected completed paths | Strict paths | Bound encounters |
|---|---:|---:|---:|
| Prewired counterfeit receipt |25600|0|0|
| Swapped receipt anchors |25600|0|0|
| Authorization bypass |130283077|0|36|
| Receipt-collector bypass |33084372|0|41|
| 44 disruptive single-wire cuts |110059|0|0|
| Neutral final-continuation cut |0|25600|0|

The two bypass controls have correct terminal role/receipt organization on the completed paths but fail intermediate provenance/readiness checks; their unfinished branches remain inconclusive. The counterfeit adds an original gamma loop to the anchor instead of the native receipt connection, so terminal population also differs. Swapped anchors retain the unlabelled receipt shapes but fail stage-relative birth provenance. The sole neutral cut is index 34 (zero-based), [[20,2],[33,1]], a continuation that is intended to become free at the final stage. All 45 cuts fully explored.

## Collector reuse investigation

Six one-stage probes replace a single existing gamma collector with delta at initialization, preserving wiring. Five yield correct terminal structure but violate readiness; the sixth does not restore the terminal contract. None is bounded. The gamma-gamma collector annihilation itself creates no agents, so merely adding a self-loop to a collector cannot make that same interaction regenerate it. Replacing a collector with delta allows births, but these tests show that extra births do not by themselves preserve the causal interface.

| Changed collector | Completed rejected paths | Outcome |
|---|---:|---|
| Core |11000|Premature readiness|
| Readiness |9320|Premature source activation|
| Output source |7640|Premature release|
| Release gate |7168|Premature reception|
| Receipt |4096|Premature authorization|
| Authorization |400|Incorrect terminal organization|

These are six local symbol-substitution probes, not a general impossibility proof. All collectors are still consumable in the positive construction. No regeneration of a collector is claimed.

## Exact material balance

| Metric | G-071 | G-072 |
|---|---:|---:|
| Regenerated roles |5|5|
| Per-stage packet agents |16|14|
| Net agents consumed per stage |14|12|
| Native births per stage |24|28|
| Native consumptions per stage |38|40|
| Rewrites per stage |19|20|
| Independent persistent receipts per stage |1|1|
| Preinstalled receipt marker agents per stage |2|1|

For sixteen exchanges: initial 229, peak 231, births 448, consumptions 640, final 37 (five successor loops, 16 original delta anchors, 16 native-born gamma receipts), fuel 320. 229+448-640=37. Net consumption falls 14.2857%, while packet agents fall 12.5%. This is an improvement under the shared functional contract of one independently anchored native receipt per exchange; exact G-071 receipt format compatibility is not preserved. No autonomous material acquisition, complete support regeneration, or indefinite operation is established.

## Reproducibility

`python g072_economy.py` generates all results. `python -m unittest -v test_g072 test_g071` reproduces twelve tests (all passed). `python g072_verify_package.py` verifies the cumulative archive after extraction. A longer combined test run timed out during inherited tests; the six new tests had already reported ok, including a slow un-memoized two-stage audit. Its partial log is retained as `g072_extended_test_log.txt`. The final regression suite uses the independent one-stage literal DAG enumeration and memoized multi-stage audits; all twelve passed. Optional slow verification: `python -c "from g072_economy import audit; print(audit(2,limit=1000000,literal=True)['counts'])"`. Archived logs are not expected to be byte-identical on rerun because execution times vary.

## Next objective — G-073: Regenerative collector interface

Investigate a collector that is itself replaced or reused while preserving its dual dependency join. Keep all five established functional roles, the native-born anchored receipt, and strict enabled-pair readiness. Compare at equal receipt encoding and functionality. Target lower net material cost than 12 per exchange, or identify a rigorously scoped obstruction. Test alternative collector topologies rather than single-symbol substitutions alone, track every native birth and surviving role, and distinguish bounded results from exhaustive rejection.
