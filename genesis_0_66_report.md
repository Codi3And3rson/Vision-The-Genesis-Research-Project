# Genesis Scientific Report — G-066

**Date:** 24 November 2026
**Objective:** Parity-balanced material exchange with regenerative infrastructure, independent outputs and schedule audit.

## Finding

Positive for finite exchange and terminal restoration, negative for full strict causal readiness. A single gamma with an auxiliary self-loop consumes a delta with an output continuation on auxiliary 1 and a next-input continuation on auxiliary 2. Gamma–delta commutation creates two deltas and two gammas. The original gamma self-loop connects the newborn deltas' principals, enabling delta–delta annihilation. Parallel gluing produces two gamma auxiliary self-loops: one at the output continuation, and the other at the next-input continuation (free at the end). This replaces the complete one-agent service core, not only a designated agent inside a preinstalled bank of service cores. The input carries the continuation, so this is not the fixed output-boundary design investigated first. The original Genesis kernel remains byte-identical.

## A. Fixed-core output screen (negative)

Enumerate connected quiescent cores of 1–4 agents with agent 1 gamma and a free principal; other symbols may be gamma, delta or epsilon. Enumerate partial indexed port matchings; for every other free output port, deduplicate by rooted port graph and marked output port. Attach one delta input principal to the gamma principal and one independent gamma observer auxiliary 1 to the selected core output port. Test clean and auxiliary-loop delta inputs. Execute minimum-ID pairs, 16-rewrite limit, pre-step population threshold 18 (last rewrite may exceed threshold), capacity 32. Acceptance requires terminal exact core isomorphism, original input consumed, native-born clean gamma/delta output docked by principal, preserved independent observer, and no residual agents. Complete turnover is additionally counted. This is a restricted deterministic search, not all schedules or all interface designs.

| Core agents | Marked cores | Designs | Quiescent | Population bound | Depth bound | Accepted |
|---:|---:|---:|---:|---:|---:|---:|
|1|2|4|4|0|0|0|
|2|62|124|124|0|0|0|
|3|1720|3440|3424|16|0|0|
|4|53492|106984|106344|600|40|0|
|Total|55276|110552|109896|616|40|0|

## B. Continuation-carried exchange (positive)

Single passive dock configuration: agents 1 gamma core, 2 delta token, 3 gamma observer. Initial indexed edges (1,1)--(1,2), (1,0)--(2,0), (2,1)--(3,1). Token auxiliary 2 free. The unique enabled interaction (1,2) creates delta agents 4,5 and gamma agents 6,7. Agent 6 principal connects to observer (3,1); agents 4,5 have connected principals. Their annihilation restores gamma auxiliary loops on 6 and 7; agent 7 has free principal. Exact map of isolated service core is 1->7, and agent 6 is the separate loop-coded output. No original service core or input survives. The output principal reaches the passive observer *before* its loop is complete; the passive dock does not consume it. There is no premature active reception in this passive single exchange, but a strict first-boundary-change gate is absent.

Per exchange, one core + one token -> four native agents -> one core + one output. Four births, four consumed agents, net zero, two fuel units. The isolated original and restored core have one gamma, one self-loop, one free principal. The output is not auxiliary-clean; it is loop-coded gamma, distinct from the fixed-core screen's target and G-060's loop-coded delta.

## C. Independent receipts and serial input continuations

For n inputs, initialize one gamma core, n delta tokens, and n gamma output observers or receivers. Token i auxiliary 2 connects to token i+1 principal, except last free. Token i auxiliary 1 connects to passive observer auxiliary 1 in dock mode, or to an independent gamma receiver principal in receipt mode. Each active receipt receiver has its two auxiliaries connected to two original marker auxiliary ports (one gamma marker, one delta marker). Receipt mode consumes the output and its receiver in gamma-gamma annihilation and the final marker pair is joined by one wire. Its marker agents' principal ports stay free at the terminal state. No future service gamma cores are preinstalled. Future input tokens and observers/receipt infrastructure are initialized in advance; this is not arbitrary runtime arrival or an infinite input source.

Audit all enabled-pair paths using memoization of exact serialized labeled state, ordered input progress, premature-next and premature-receiver flags. Capacity 8n+8, fuel 3n+8. Stop on quiescence, resource bound, or 100000 memoized-node bound. Terminal acceptance: all n tokens consumed in order, original core absent, every output a native-born loop-coded gamma docked to its own unchanged passive observer (or every original marker pair joined in receipt mode and all receipt receivers consumed), and exactly one isolated native-born gamma loop remaining with free principal, checked via explicit port-preserving graph isomorphism. Readiness flags record whether a gamma receiving the next input or a gamma output interacting with its independent receiver lacks its auxiliary self-loop at the instant of interaction. 'success_strict' means neither flag; in passive mode it only tests the next-input readiness, not first boundary attachment timing. No resource bounds were reached.

| n | Passive paths | Passive ready-next paths | Receipt paths | Receipt strict paths | Receipt audit states | Receipt peak population |
|---:|---:|---:|---:|---:|---:|---:|
|1|1|1|2|1|6|7|
|2|2|1|25|4|34|13|
|3|5|1|632|28|103|19|
|4|14|1|24475|280|263|25|
|5|42|1|1282610|3640|622|31|
|6|132|1|84863320|58240|1412|37|
|8|1430|1|635826313015|24344320|6829|49|

All complete paths have correct terminal states. For n=8 receipt mode, 622073191800 paths have both readiness violations, 13656778815 have premature next input only, 71998080 have premature receiver only, 24344320 have neither. Therefore full cycle-by-cycle schedule independence is not established. There is a concrete two-order counterexample even with one active output receiver. The receipt may interact before output-loop formation, yet later delta annihilation completes the marker wire and restores the core. No causal gate is claimed. Persistent here means quiescent marker wire within the initialized experiment, not resistance to arbitrary later environmental interactions.

Passive mode uses 2n rewrites, 4n births and 4n consumptions; population initially/finally 2n+1. Receipt mode uses 3n rewrites, 4n births and 6n consumptions; population initially 4n+1 and finally 2n+1. Eight receipt inputs require 24 fuel units, 32 births, 48 consumptions, 33 initial agents, 17 final agents, maximum 49 over the audited states. The host provisions the initial graph then calls only Universe.rewrite on enabled pairs. All resource counts include external initialized receiver and marker material, which must not be confused with the one-agent service core.

## D. Controls and reproducibility

All 3 single-edge deletions from the passive one-input world and all 5 from the one-input receipt world were tested as different initial worlds. Across the 8 configurations all 10 terminal paths rejected, no bounds reached. Unbalanced one-agent consumption with unchanged core and markers is ruled out by G-065's exact parity theorem; no attempted illegal host operation is needed. The experimental code uses read-only induced copies for terminal graph comparisons, not graph changes during execution. Six new tests reproduce all continuation audits and cuts, replay all saved representative traces against the native kernel, confirm the material budget and timing counterexamples, and rerun the 1–3 agent subset of the fixed-output screen. The full four-agent screen was executed once; `python g066_exchange.py` reruns it and the complete audits. Inherited G-065 six tests also passed. No independent third-party validation is claimed.

## Limitations and next objective

The successful construction is a minimal finite transducer, not a general regenerative service or a biological metabolism. Output continuation is encoded in input wiring. A chain of input tokens and output apparatus is preinstalled, though service cores are native-born. It does not implement the earlier clean carrier interface, arbitrary incoming messages, autonomous input sourcing, duplicate-token rejection, or strict causal gating. G-067 should synthesize a native readiness gate that makes each successor's loop completion necessary for the next input to become active and ensures the output receiver cannot activate before the output loop is complete. Preserve the one-core material accounting and test exact per-cycle maps, independent outputs and all schedules. Avoid counting terminal convergence as strict recurrence.
