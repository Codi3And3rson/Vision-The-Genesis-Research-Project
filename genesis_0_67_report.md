# Genesis Scientific Report — G-067

**Date:** 24 November 2026  
**Objective:** Causally protected regenerative exchange.

## Result

Positive, bounded construction: one loop-coded gamma service core receives a continuation-bearing delta, is consumed, and is replaced by a native-born gamma with the same auxiliary self-loop. A native readiness gate waits for both internal cleanup interactions; only then does it enable a separate output source. The source generates a loop-coded gamma output, whose own cleanup and collector interaction arm an output-release gate. The released output activates an independent gamma receiver; the receiver arms the final gate, which creates a receipt record and enables the next input. All tested enabled-pair schedules preserve these dependencies. No original kernel edits or runtime graph provisioning occur.

This is not a direct conversion of the incoming delta into the external gamma: the internal commutation produces a collector signal and successor core, while the external output is produced by an additional, initially dormant gamma–delta source supplied per stage. Future support circuitry, input tokens, sources and receipt markers are prewired. No future service-core agents are installed. Autonomous support regeneration remains unproved.

## Construction and causal proof

`g067_protected.py::world` provides complete indexed port wiring and role lists. Each stage uses 16 preinstalled agents: token, core collector, two readiness gate agents, two output-source agents, output collector, two output-release gate agents, external receiver, two final gate agents, two release-record markers and two receipt markers. There is one original service core for the entire sequence. All gates are dormant gamma pairs. Initial wiring enables only the first core–token interaction. The two internal newborn deltas face each other because the core is loop-coded. Their annihilation connects the two auxiliary ports on each newborn gamma. One newborn gamma has its principal attached to the collector; the collector's two auxiliaries attach to the readiness gate principals. Gamma–gamma collector annihilation and delta–delta cleanup can occur in either order, but both must occur to connect the gate principals. The second newborn gamma is the successor; its principal is routed through the readiness and final gates.

Readiness gate annihilation joins the dormant output-source principals and connects the successor core to the final gate's continuation. The output source repeats the same collector/cleanup pattern to arm the release gate. Release gate annihilation joins the output gamma to the external gamma receiver and connects the release-record markers. The output is loop-coded before the receiver becomes active. Receiver annihilation connects the final gate principals through the output's self-loop. The final gate connects the receipt markers and splices the successor principal to the next delta token, or leaves it free at the end. All markers have only one auxiliary connection in the final state. No gate is selected by the host except as an ordinary enabled native pair.

Per stage: core commutation; two independent cleanup/collector steps; readiness gate; output commutation; two independent output cleanup/collector steps; release gate; external reception; final gate. Ten rewrites, with two independent binary ordering choices. No next stage can become active before the final gate. This gives 4^n paths for this finite serial construction. The state-graph audit includes full labeled graph, resource counters, tracked core/output identities and cumulative violations in the memoization key. It checks readiness both at enabled-pair appearance and at rewrite selection, and checks native-born lineage, output loop, both marker connections, final core isomorphism including port indices, and terminal quiescence. These are properties of the demonstrated family, not all Genesis graphs.

## Results

| Exchanges | Strict terminal paths | Unique audited states | Rewrites per path |
|---:|---:|---:|---:|
|1|4|13|10|
|2|16|25|20|
|3|64|37|30|
|4|256|49|40|
|8|65536|97|80|
|16|4294967296|193|160|

All baseline paths strictly accepted; zero bounded or rejected branches. Counts use exhaustive memoized path counting, not independent trials. At 16 stages: 257 initial agents and 321 wires; peak 259 agents; 128 births and 320 consumptions; final 65 agents (one native-born core and 64 original marker agents), 33 wires, 16 release records and 16 receipt records. Fuel expenditure 160. Population difference -192 equals 128-320; parity conserved. Core alone is restored exactly up to agent renaming; the whole environment is not restored.

## Counterfactuals

All 41 original wires of the two-stage world were independently deleted before initialization. 39 cuts yield 327 rejected terminal paths in total. Two final-stage continuation cuts (indices 21 and 26, zero-based) yield 32 strict paths in total: they are neutral because the final successor's principal is meant to become free anyway. No resource bounds. Three bypass controls preserve terminal records while violating strict boundary timing:

| Bypass | Terminal-only paths | Strict paths |
|---|---:|---:|
| Core continuation bypasses readiness and receipt |1011868|0|
| Core continuation bypasses receipt only |128128|0|
| Output continuation bypasses release gate |1648|0|

These are alternative initial graphs, not runtime host rewiring. The stricter criterion includes premature enabling even if the scheduler delays actual consumption; hence every bypass path is rejected under strict timing. Representative complete traces and violation categories are archived. The two neutral cuts are explicitly retained, not discarded.

## Reproducibility and limits

Run `python g067_protected.py` to recreate the JSON results and `python -m unittest -v test_g067` for six tests, including all audit reproduction, archived native trace replay, resource accounting and initial activity. The original kernel SHA-256 is `67ae1afcbac32ca8d6422c95c331dfda5bba367cda8d6d4cfd2b85b9cec1ace2`. This experiment introduces an analyst-designed collector, independent output source and three gate pairs per stage; future per-stage infrastructure is consumed rather than regenerated. It uses one loop-coded input family, finite resources and depths up to sixteen. The output is loop-coded, not auxiliary-free. This is a verified causal primitive, not biological metabolism, independent intelligence, unbounded recurrence, or a complete self-reproducing organism.

## Next objective — G-068

Support-circuit regeneration: replace the per-stage stock of collectors, output sources and gates by a reusable or natively reconstructed module. Require exact role-relative port graph isomorphism of the complete functional module, independent output receipts, material balance including environment, and all-schedule readiness. Test sequential input supplies without preinstalling the next stage's support circuitry; distinguish a replenishment supplied by an explicit input from endogenous regeneration.
