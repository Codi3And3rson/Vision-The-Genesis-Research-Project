# Genesis G-084 — Later-generation delta inheritance

## Status

Verified protected later-generation delta regeneration, with separate protected carrier and receipt variants. All first-generation deltas are consumed in each completed exchange. This is a new two-role service, not an equivalent-functionality replacement for the existing five-role G-074 service. All material packets are preinstalled; no autonomous resource acquisition or indefinite operation is asserted. The founding kernel is unchanged.

## Construction

Let D be the original delta with auxiliary self-loop. The six-agent packet comprises gamma t (input), gamma h (second-generation trigger), delta c (first-generation cleaner), delta d (second-generation cleaner), gamma e and gamma f (crossed splices). The fixed wires, in indexed port notation, are:

```
D.1-D.2; D.0-t.0
t.1-h.0; t.2-c.0
h.2-d.0; d.1-d.2
c.2-e.0; c.1-f.0
e.2-f.2
```

For direct inheritance, h.1-e.1 and f.1-next_t.0 (free for the last packet) are added. The first commutation t/D creates deltas P,Q and gammas A,B; P.0 meets h.0, Q.0 meets c.0, A.0 meets B.0. The second commutation h/P creates deltas R,S and gammas T,U. S.0 meets d.0, R.0 is connected to e.1. The first gamma pair's crossed annihilation and Q/c's parallel annihilation, together with the second commutation, connect T.0 to e.0 and U.0 to f.0. The S/d parallel annihilation connects T.2-U.2; T.1 and U.1 attach to R.1 and R.2. The crossed T/e and U/f annihilations connect R.1-R.2 via e.2-f.2, and couple R.0 to next_t.0 via e.1, f.1 and the S/d cleanup path. The latter connection cannot be established before both splices and S/d annihilation. All of P,Q,A,B,S,T,U and the six packet agents are absent at the boundary. R is a later-born native delta and exact indexed self-loop successor.

This differs from G-083, where the surviving delta was produced by the initial commutation and the independently postponable first gamma pair could not signal completion. Here both first-born deltas are consumed. No runtime topology edits, scheduling restrictions or added rules are used.

The direct partial order after the first rewrite consists of six events h (second commutation), c (first delta cleanup), k (first gamma cleanup), d (second delta cleanup), e and f (gamma splices). Constraints: h precedes d; h,c,k each precede e and f. The exact 48 linear extensions were separately enumerated. In 36 the final gamma splice closes the loop and authorizes continuation simultaneously; in 12 the loop is already closed but the delta cleaner is still pending, so continuation waits. An independent literal two-stage prefix enumeration confirms these counts. The crucial property is readiness before exposure, not necessarily same-step closure in all orders.

## Carrier and receipt variants

The carrier variant replaces h.1-e.1 with h.1-x.1, and connects a persistent gamma source to e.1. f.1 connects to a delta source token y. The six-agent delta preparation now gates the gamma source interaction, rather than directly connecting R to the next input. The protected carrier adapter follows the G-074 local construction: y.1-a.0, a.1-j.0, a.2-j.1, j.2-x.0, where a is delta, j and x gamma. The source successor is the fourth birth of source/y and is connected to the next stage's e.1 via y.2. The native gamma carrier is the fourth birth of the adapter commutation. x consumes the clean carrier and joins R.0 to the next input through x.1/x.2. The last continuation is free. This has an independent actual reception event but no persistent record.

The receipt variant adds gamma b, delta rc, gamma g and delta anchor m; x is delta instead of gamma. y.2-b.0 and j.2-b.1, b.2-x.0 replace the former source continuation and receiver wire. The temporary fourth birth of source/y is consumed by b, whose splice is required for external reception. x.1-rc.0, rc.1-g.0, rc.2-m.1, h.1-g.1, g.2-next_t.0; x.2 connects to next e.1 for the new gamma source successor. Nested receipt commutation, borrowed from G-072, creates a native gamma loop on the designated delta anchor. Both receipt cleanup paths must finish before the next delta trigger becomes enabled. The auditor checks receipt first appearance specifically during the two newborn deltas' annihilation, exact birth ID, designated anchor and persistence through subsequent exchanges. The record is G-072-shaped (gamma loop principal attached to delta anchor aux1; anchor other ports free). This is not a complete five-role integration; source successor in the receipt variant derives from the receiver commutation, not the original source commutation.

## Exact finite audits

Every enabled pair is explored; strict-prefix failures are irreversible and terminate that prefix. Memoization retains labeled topology, native IDs, fuel/tick, commutation events and receipt reception history. Capacity and fuel bounds are explicit. A strict result requires exact role lineage, designated interaction partners, full delta reconstruction before source and subsequent input, fully looped carrier before receiver, actual receiver event before next input, and clean final population with explicit port-preserving mapping. For receipt variant native provenance and persistence are checked on each transition. No baseline or control resource bounds occurred. Schedule counts are exact within these finite initialized graphs, not empirical trials or general infinite-operation claims.

| n | Direct schedules | Carrier schedules | Receipt schedules |
|---:|---:|---:|---:|
|1|48|240|6000|
|2|2304|57600|36000000|
|3|110592|13824000|216000000000|
|4|5308416|3317760000|1296000000000000|
|8|28179280429056|11007531417600000000|1679616000000000000000000000000|
|16|794071845499378503449051136|121165747909451065589760000000000000000|2821109907456000000000000000000000000000000000000000000000000|

For tested n the counts factor as 48^n, 240^n, 6000^n. At n=16 the auditor visited 289,433,673 distinct labeled memoized states respectively. Each graph starts with only one active pair; per-stage readiness is an intrinsic condition in the tested graph. The independent literal one-stage enumeration checks all 48,240,6000 schedules without memoization and the direct prefix test checks the 48 legal first-stage schedules in a two-stage graph. The archived trace replay checks exact rewrite hashes and all role births and final receipt anchors.

## Material accounting (16 exchanges)

| quantity | direct | carrier | receipt |
|---|---:|---:|---:|
| original persistent roles |1|2|2|
| packet agents/exchange |6|10|14|
| initial |97|162|226|
| audited peak |101|166|230|
| births |128|256|384|
| consumptions |224|416|576|
| final |1|2|34|
| net consumed/exchange |6|10|12|
| rewrites/exchange |7|13|18|
| total rewrites |112|208|288|
| persistent receipts |0|0|16|

Receipt variant final population = two regenerated roles + sixteen native gamma receipt agents + sixteen original delta anchors. 226+384-576=34. The persistent role encodings differ from G-074 and the receipt service has fewer roles, so its twelve-agent consumption is not a verified economy gain at equivalent five-role functionality. The direct delta stage consumes six agents, versus the earlier unprotected two-agent delta chain; protection is not free.

## Counterfactuals

Two-stage individual wire cuts: direct 19, carrier 32, receipt 42 (93 total). All except four are rejected. The two direct neutral cuts are final-stage d auxiliary self-loop and final-stage h.1-e.1, because no next input exists and all leftover endpoints become free. The carrier and receipt neutral cuts disconnect final-stage h.1 from its continuation gate; that endpoint also terminates free. These do not validate deletion at an internal boundary.

| variant | incorrect quiescent paths | first unsafe prefixes | strict paths on neutral cuts |
|---|---:|---:|---:|
| direct |5046|49|4608|
| carrier |198342|11617|57600|
| receipt |48722118|36294097|36000000|

Control bypasses: direct, carrier and receipt premature continuation each yield 5 unsafe prefixes; source bypass yields 1; release bypass 96; swapped receipt anchors 6000. No strict successes or bounded branches in controls. Counts are prefix multiplicities or terminal paths, not probabilities. The unchanged G-074 full service is independently re-audited for 1,2,4,8,16 exchanges, all 400^n paths strict (529 states for n=16).

## Reproduction and scope

```
python g084_experiment.py
python -m unittest -v test_g084 test_g083.TestG083.test_all_postponements test_g083.TestG083.test_exact_native_trace_replay test_g083.TestG083.test_baseline
python g084_verify_package.py
```

Six new and three selected inherited tests passed. The expensive G-083 full synthesis regression was not repeated; its archived files are preserved byte-for-byte. This is constructive synthesis rather than exhaustive minimality search, and the material cost is not claimed minimal. The three variants and receipt adapter were selected by the researcher. No new kernel laws, autonomous packet production, intelligence, indefinite self-sufficiency or equivalent five-role material reduction have been established.

## Next objective — G-085: Mixed-encoding five-role integration

Integrate a later-generation delta role into the five-role architecture while retaining independently observable intermediate reception and G-072-shaped native receipts. Measure the added material cost first; investigate shared cleanup connections and whether the same readiness join can replace existing support material. Audit every enabled schedule and exact boundary mapping; keep persistent infrastructure and consumable material separate. Preserve the founding kernel. The target is equivalent five-role functionality, not merely a lower count achieved by dropping roles.
