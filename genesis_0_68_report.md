# Genesis Scientific Report — G-068

**Date:** 24 November 2026  
**Objective:** Native support-circuit regeneration.

## Finding

Positive partial support regeneration: the G-067 service core and the independently operated output source can both be regenerated natively in one finite serial protocol. No successor service-core or output-source gamma is preinstalled. Every enabled-pair schedule at tested depths 1, 2, 3, 4, 8 and 16 satisfies strict readiness, output release and receipt ordering. Three gate pairs, three collectors, two delta source/input tokens, a delta receiving token and four markers per exchange remain preinstalled. The complete support module is NOT restored. No claim of autonomous reproduction or intelligence is made.

## Construction

The two persistent roles are distinct gamma agents with each agent's auxiliary ports joined by a self-loop. The core's principal is initially connected to the first input delta; the source's principal is connected to the auxiliary of the first dormant readiness gate. The original G-067 three-gate control flow is retained, except that the output receiver is a delta rather than gamma. The output receiver's first auxiliary connects to a new gamma collector (whose two auxiliaries lead to the final gate principals); its second auxiliary is connected to the next readiness gate's source-side auxiliary, or is free on the final exchange. All wires are established at initialization.

At each stage the service loop commutes with the input delta. A gamma collector annihilation and a delta-delta cleanup, in either order, arm the readiness gate and restore the successor service loop. The readiness gate arms the output source and routes the successor core to the final gate. The output source commutes with the source delta, producing a gamma collector signal and a separate native-born gamma output. A second independent pair of cleanup interactions arm the release gate, which records release and delivers the prepared loop-coded gamma to the independent delta receiver. The receiver commutation produces two gammas: the receipt collector signal and a native-born successor output-source loop. A third independent pair of cleanup interactions arm the final gate only after source reconstruction and reception. The final gate produces the receipt record and enables the next input. The source successor remains at the next dormant readiness gate until the next service core has reconstructed. No runtime host graph edits or injections.

The full sequence is 12 rewrites: 3 commutations (each births four agents), 3 delta-delta annihilations, 3 gamma-gamma collector annihilations, and 3 gamma-gamma gates. Each cleanup phase allows two orders, hence 8^n finite schedules. The verifier checks enabled interactions (not just selected rewrites), both role lineages, loop topology, final gate receipt and exact role-relative boundary at every completed exchange. For the two-agent persistent projection (two disconnected gamma loops), the explicit mapping is role-preserving; principal connections to the external packet are checked separately. This is NOT isomorphism of the entire initialized world or all support gates.

## Results

| Exchanges | Strict paths | Memoized states | Rewrites |
|---:|---:|---:|---:|
|1|8|16|12|
|2|64|31|24|
|3|512|46|36|
|4|4096|61|48|
|8|16777216|121|96|
|16|281474976710656|241|192|

Zero bounded or rejected baseline branches. Path counts are exact combinatorial counts over a memoized labeled-state DAG, not independent simulated trials. At depth 16: initial 258 agents and 322 wires; peak 260 agents; 192 births and 384 consumptions; terminal 66 agents and 34 wires. Terminal agents are 64 original marker agents and two native-born loops. 16 release and 16 receipt records. 192 units of fuel consumed. Per stage 16 preinstalled agents still consumed or retained as markers; 12 are consumed and four remain. Compared with G-067, the original output source is reused by native replacement, but an added per-stage receipt collector offsets the saved per-stage source: total initial population is one greater and per-stage population demand remains 16. The protocol also costs two more rewrites per stage than G-067. No overall material-efficiency improvement is claimed.

## Counterfactuals

42 individual wire deletions in the two-stage world: 40 yield 963 rejected terminal paths total. Two final-stage free-continuation cuts (indices 21 and 25, zero-based) each preserve 64 strict paths. They are neutral because the final core/source continuations are intended to end free. Two bypasses preserve terminal results but violate strict readiness: core/receipt bypass 781,920 terminal-only paths; output-release bypass 13,456 terminal-only paths. Zero strict paths for either. All are alternative initialization worlds, not runtime edits.

## Bounded topology screen

A separate screen extends G-066's fixed core search to accept a clean OR self-looped gamma/delta output, with either a fixed core output port and clean/looped delta input or an input-supplied output continuation (one delta auxiliary attached to a marker, other free). Connected dormant cores of 1–4 agents, input principal on gamma agent 1, all other kinds gamma/delta/epsilon, partial port matchings; deduplicate by rooted port code. Minimum-ID schedule, maximum 20 rewrites and pre-step population threshold 20, capacity 32. Exact terminal core isomorphism and native-born output principal attached to marker; core's mapped root principal free. Counts: 6, 162, 4,313, 128,828 designs respectively; 133,309 total; 132,653 quiescent, 616 size-bounded, 40 depth-bounded. One successful single-agent G-066 witness, zero support-replacement witnesses with 2–4 agents. This screen is not exhaustive over all possible packet encodings, larger modules, or schedules. The four-agent screen ran once; the smaller cases were reproduced by tests.

## Reproduction

Run `python g068_regenerate.py`, `python g068_screen.py 4`, `python -m unittest -v test_g068 test_g067`, and `python g068_verify_package.py`. Archived native traces include pre/post hashes and agent births/consumptions. The original kernel remains SHA-256 `67ae1afcbac32ca8d6422c95c331dfda5bba367cda8d6d4cfd2b85b9cec1ace2`.

## Next objective — G-069

Regenerative coordination gates: replace at least one of the three per-stage consumed gate pairs or collectors with a native-born successor of the same role and boundary, while preserving both persistent loops, all-schedule readiness, release and receipt records. Measure per-stage external material demand; distinguish recurrence of a functional role from true closed support restoration. Require no preinstalled future instance of the regenerated role. Ultimately test complete support regeneration with explicit input/output resource accounting.
