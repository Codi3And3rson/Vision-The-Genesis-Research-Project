# Genesis G-086 — Regenerative cleanup infrastructure

## Result

Verified a finite five-role mixed-encoding service in which the persistent gamma collector performs a cleanup function previously assigned to the disposable delta cleaner. The collector itself is consumed and regenerated through two successive commutations. The independent intermediate and downstream receptions, later-generation delta core, persistent native-born receipts and guarded next input are retained. The new internal contract permits the collector to participate in reconstruction before the core is fully restored; this is not strict equivalence to G-085's internal ordering. The original delta cleaner is replaced functionally, not reproduced as a delta. Net consumption falls from 18 to 16 agents/exchange, still above G-074's 14 and the 12-agent target.

## Exact construction

Implementation: `g086_cleanup.py`. Five initial roles, ordered core (delta), collector, source, release, authorization (gamma). Each has indexed auxiliary self-loop 1--2. Each packet has 18 original agents: gamma t,h,v,f,j,x,z,w,g,b; delta c,k,y,e,rec,rc,m,at. All initial wiring is established before the first rewrite. Indexed within-packet edges (agent name followed by port):

```
t1-h0   t2-c0   c2-v0   c1-f0   v2-f2
v1-k0   f1-j1   k1-j0   j2-x0
x2-y0   y1-z0   z2-e0   e1-w0   w1-y2   w2-rec0
rec1-rc0   rc1-g0   rc2-m1   g2-at0   at1-b0   h1-b1
```

First role principals attach to t0,h2,x1,z1,g1 respectively. Interstage links b2->next t0, k2->next h2, rec2->next x1, e2->next z1, at2->next g1. Last-stage continuation ports are free. Initial graph contains exactly one active pair, original core and t.

Relative to G-085, remove disposable d and adapter a. Replace h2-d0 with current collector principal at h2. Change v1 to k0, f1 to j1, k1 to j0, k2 to next h2. All downstream circuitry is unchanged. G-085's core initially commutes with t, then first newborn delta t+0 commutes with h. First newborn delta t+1 is consumed with c. The later core successor is h+0; the other later delta h+1 now commutes with the current collector rather than annihilating with d. Here event names plus offsets denote the exact native birth IDs (event base = next_id immediately before its gamma-delta rewrite). This shared cleanup commutation is named clean. It produces deltas clean+0/1 and gamma descendants clean+2/3. After the native v/f splices, clean+2 is routed to k, which commutes and yields k+3 as the next collector, and clean+3 becomes the intermediate carrier. The k+2 temporary gamma interacts with j, and the cleanup dependencies gate carrier exposure. Both v/f splices, the relevant delta cleanup and collector regeneration must have completed before x can receive clean+3. The subsequent source, release, downstream receiver, nested receipt and authorization are inherited. Successors are h+0, k+3, rec+3, e+3, at+3. Receipt rc+3 is a native gamma self-loop attached to m1; the first completed receipt must arise in rc+0/rc+1 annihilation and persist.

## Verification

Strict-prefix auditor enumerates every enabled pair, rejects invalid prefixes irreversibly, and memoizes indexed graph, native events, received set, receipts, tick and fuel. No runtime host edits. The auditor checks the later delta ancestry, cleanup partner, second collector commutation partner, independently enabled receiver x only when the delta and collector and carrier are complete and preparation helpers absent, source only after reception, release only after source loop is ready, downstream receiver only after release successor ready, authorization only after receipt, all five exact role shapes and principal attachments at stage boundaries, and exact terminal population. No bounded baseline branch. Capacity and fuel are explicit in code; no claim about arbitrary other settings.

| n | Strict schedules | Memoized states | Peak |
|---:|---:|---:|---:|
|1|33440|59|29|
|2|1118233600|117|47|
|3|37393731584000|175|65|
|4|1250446384168960000|233|83|
|8|1563616159681226298109827481600000000|465|155|
|16|2444895494816266176784624083100489890230124309314598338560000000000000000|929|299|

Counts match 33440^n in the tested finite graphs. The independent nonmemoized preparation enumeration counts 836 successful prefixes to first enabled intermediate receiver, all structurally and ancestrally ready. Of these, 444 execute the internal k commutation before the later delta loop closes; 392 execute it after closure. The shared cleanup interaction itself necessarily precedes full core completion because it consumes h+1. Thus the internal ordering has been changed explicitly. The unchanged downstream contributes 40 schedules per prepared prefix in the tested integrated graph. The independently enumerated preparation is not a full literal enumeration of all 33440 full schedules. Full baseline counts come from memoized audits. Each archived successful native trace is independently replayed against the kernel, with exact step digests, lineage and receipt assertions.

## Controls

Two-stage bypass results: carrier gate bypass 328 unsafe prefixes and 173888000 accepted completed paths; downstream release bypass 836 unsafe prefixes; continuation bypass 5 unsafe prefixes; swapped anchors 16720 unsafe prefixes. The carrier bypass fails universal safety despite allowing some safe paths. Independent literal one-stage preparation bypass: 328 unsafe prefixes and 130 safe prefixes. All four controls have counterexamples. Of 57 single-wire cuts, 56 disrupt strict acceptance; cut 46 is neutral final-stage continuation. Aggregate wire-cut outcomes: 1921204689 rejected quiescent paths, 587223961 first unsafe prefixes, 1118233600 strict paths (neutral cut only). No search bounds on these controls. Counts include prefix multiplicities, not probabilities. G-085 and G-074 baseline audits at n=1,2,4,8,16 reproduce 9600^n and 400^n respectively.

## Material balance

G-085: 5 persistent roles, 20 initial packet agents/exchange, 2 final receipt agents/exchange, net 18, 27 rewrites. G-086: same 5 role count, 18 initial packet agents/exchange, 2 final receipt agents/exchange, net 16, 26 rewrites. 11.111% lower recurring net consumption and 3.704% fewer rewrites. At n=16: initial 293, peak 299, births 576, consumed 832, final 37, 416 rewrites, 32 independent receptions, 16 receipts, 16 collector cleanup lineages. 293+576-832=37. No separate persistent cleaner is added: the existing collector inherits the cleanup function. The higher peak excess over initial population (6 rather than 4) reflects extra overlapping internal commutations.

## Limitations and next objective

This is a constructive result, not a minimum-cost proof. The G-085 exact internal collector-after-core contract is not preserved. Independent external receptions and guarded continuation are preserved. The original disposable delta cleaner is eliminated rather than literally regenerated with its original symbol; the gamma collector supplies the cleanup function and regenerates itself. Other cleaners, triggers and receipt anchors remain preinstalled. No autonomous resource acquisition, unbounded operation, or exact preservation of every internal event has been established. Only selected G-085 regressions were rerun, not its expensive economy screen. No full literal enumeration of all complete 33440 schedules was performed; the preparation was independently enumerated and full service memoized. Next: G-087 — Shared cleanup economy at equivalent external boundaries. Investigate whether the remaining support agents can serve multiple cleanup functions or be replaced by regenerative roles, with 14 or fewer net consumed agents as the immediate target and 12 as the stretch target. Preserve the five mixed roles, later-generation ancestry, both independent receptions and persistent receipts; explicitly distinguish internal scheduling changes from external readiness. Do not alter the founding kernel.
