# Genesis G-212 — Native Inaccessibility, Renewal, and Liveness

**No construction in the tested family satisfies both safety and liveness.** Exhaustive native execution of all six uniform gate-copy port assignments finds four unsafe variants and two safe but permanently blocked variants. The latter have a mathematical inaccessibility invariant, but that same invariant prevents renewal and subsequent input processing. Dynamic, self-renewing protection remains open.

G-212 also strengthens G-211's partial result: every maximal native execution of the original two-packet construction ends with an exact renewed terminal module. However, every one permits premature input activity, and most never visit the required intermediate renewal boundary. Eventual reconstruction is not protection of admission.

## Contract and focused family

The module remains G-211's two gamma loops `C,H` and three-port gamma gate `A`. Both inputs are copies of the same six-delta packet, with the same five incoming and five outgoing roles. No gamma replacement gates occur in the input supply. The experiment changes only the assignment of the three physical ports of packet agent `R`, uniformly in both packets.

A tuple `(e,s,c)` gives the physical ports used for `R`'s gate entry, service signal, and outgoing continuation. Physical port 0 remains principal under the founding kernel; ports 1 and 2 remain auxiliary. All six assignments are tested. No interaction rule or meaning of a port is changed.

**Safety:** before the first complete native core/helper/gate return, no principal pair involving any agent of packet two may be enabled. The return requires the exact labelled module, an intact second packet, and no unexplained material. Once that boundary has actually been reached, packet-two activity is legitimate even though processing changes the module again. A read-only admission-history flag records this distinction; it never suppresses a rewrite.

**Liveness:** a native path must be able to reach that first renewal boundary and then process packet two to an exact terminal module return. We separately measure whether every maximal path reaches the terminal result, and whether it passed through the required intermediate boundary.

Every enabled pair is explored, including premature pairs. There is no preferred scheduler, withholding of enabled input interactions, host-side synchronization, live rewiring, gate bank, or kernel change. Initial organisations are explicitly prepared hypotheses, not claimed spontaneous discoveries.

## Exhaustive results

| R assignment `(e,s,c)` | Reachable states | Maximal native schedules | Safety | Renewal then subsequent processing |
| --- | ---: | ---: | --- | --- |
| `(0,1,2)` | 4,644 | 8,917,778,520 | Fails on every schedule | Possible, but already unsafe |
| `(0,2,1)` | 2,943 | 26,280,932 | Fails on every schedule | Fails; residual input material remains |
| `(1,0,2)` | 195 | 3,667,356 | Fails on every schedule | Fails; inputs consumed, wrong terminal module |
| `(1,2,0)` | 19 | 30 | Safe | Fails; permanent blockage |
| `(2,0,1)` | 195 | 3,667,356 | Fails on every schedule | Fails; inputs consumed, wrong terminal module |
| `(2,1,0)` | 19 | 30 | Safe | Fails; permanent blockage |

In total, **8,015 states and 26,565 transitions** encode **8,951,394,224 maximal schedules** across the six initial graphs. These are exact path counts, not independent trials or probabilities. Zero paths satisfy both the safety history and the complete renewal/processing requirement.

All graphs close completely. No branch reaches the declared 50,000-state or 40-event exploration bound, the 80-agent capacity, or the 80-event fuel budget. The observed maxima are 30 agents and 22 rewrites. Every edge increases the native event count by one, and the complete reachable graphs are finite and acyclic. Thus their results cover every native schedule of these exact two-packet constructions, including all possible interleavings; no fairness assumption or unexamined infinite rewrite execution is required.

For original assignment `(0,1,2)`, all schedules finish after 22 rewrites with both packets consumed and a correct native terminal module. Exactly **951,105,600** schedules visit the first renewal boundary before subsequent processing; **7,966,672,920** skip that intermediate boundary through early packet activity. Both groups are unsafe because enabledness violations occurred before admission. The first group's existence establishes liveness possibility, not safe control.

## Proven local invariants

These arguments use the kernel's principal-port activation and local replacement rules. They are separate from absence of counterexamples in a finite enumeration.

### Principal-facing gate entry necessarily exposes the next packet

For either assignment with `e=0`, `A.0—R₁.0` is initially an active pair. Another interaction cannot consume either endpoint or change this wire: an agent's unique principal port determines its active partner. Until this pair fires, the next gate-entry slot `R₂.0` is still attached to an auxiliary of `R₁`, so the complete next module is not restored.

When `A—R₁` commutes, the continuation auxiliary is replaced by a newborn gamma principal directly against `R₂.0`. That gamma's auxiliary ports still connect to the two fresh deltas in the commutation square; they are not the required external gate connections. Therefore this event creates premature next-packet activity. Every finite maximal execution must eventually select the persistent pair. The complete finite graphs independently confirm that all maximal executions are unsafe. This is an obstruction for this wiring, not a theorem about every native architecture.

### Principal-facing continuation makes the chain permanently inaccessible

For either assignment with `c=0`, let `a=e` be the auxiliary entry port. The continuation chain is

```text
Rᵢ.0 — Rᵢ₊₁.a
Rₙ.0 — inert tail-anchor auxiliary
```

The tail anchor cannot interact: its principal is joined to its own auxiliary. Consequently `Rₙ` cannot interact or have its principal connection changed. Backward induction gives the same result for every preceding `Rᵢ`. No local rewrite can alter one of these fixed wires without consuming an endpoint.

Then `A.0—R₁.a` is permanently blocked. The first `S` and `U` principals, attached to auxiliaries of `A`, are also blocked. Forward along the remaining continuation wires, later `S,U` agents cannot interact; later `D` principals remain on unchanged `U` auxiliaries, and their `T,B` successors remain blocked as well. Thus no agent in a later packet can become active.

This establishes native inaccessibility for **any finite chain with this wiring and these inert caps**, not just the two-packet run. It simultaneously excludes gate renewal and subsequent processing. The original gate's fixed connection cannot become the next module's gate connection. The blocker is permanent rather than self-renewing. In the enumerated two-packet cases, all 30 schedules per variant stop after seven events, before admission.

The service-principal assignments (`s=0`) have no claimed general invariant here. Their complete finite graphs establish unsafe release and failure of the exact terminal module. Their shortest premature prefixes contain ten events and are preserved.

## Additional internal-blocker attempt

One small alternative puts a new gamma blocker inside the module, with its principal attached to `A`'s auxiliary, rather than giving it another exposed copy entry. A separately prepared graph then routes the outgoing copy lane through the blocker's auxiliaries. The original core, helper, gate, and blocker are all counted as initial module structure.

This fails after two legal gamma-delta commutations: the second exposes the future `R` principal against a newborn delta while the original core and helper have not operated. Its complete initial graph, two events, final graph, and enabled pair are retained in `g212_internal_blocker.py` and the evidence. This is an exact counterexample to safety for that local insertion. No complete repeated interface, exhaustive liveness analysis, or positive renewal result is claimed for it.

## Counterexample preservation and limits

`g212_graphs.json` preserves the complete transition DAG for every port assignment: initial graph, every enabled-pair edge, full-state digests, readiness observations, and the admission-history rule. This compact 2.81 MB archive retains all violating histories without printing billions of linear traces. Any path can be replayed using the unchanged kernel. Tests reconstruct every archived node and independently check every outgoing edge against the complete native active-pair list.

`g212_evidence.json` includes each shortest premature prefix, one full witness per terminal/history class, and the internal-blocker counterexample: 12 explicit witnesses with 142 event records. The selected witnesses explain the results; no schedule selection enforces the safety property. The full graphs determine it.

These are exhaustive results for the declared finite family, plus the two scoped local arguments above. They do not prove that every Genesis organisation must fail. The internal-blocker insertion is a finite counterexample investigation only. The implementation explicitly reports unresolved results if a state, event, or kernel-resource bound is encountered; tests exercise that failure mode.

The remaining mathematical requirement is a native path that can change the blocking connection after restoration while leaving no earlier path into the next packet. That path and its support must themselves return as part of the complete module. The tested frozen chain has no such path; moving a copy boundary behind an internal blocker exposes another early interaction instead. No external synchronization has been imposed to conceal either failure.

Seven focused tests and eleven existing kernel/archive tests pass. Both evidence files reproduce byte-for-byte, the founding kernel is unchanged, and recorded inherited artifact hashes match. Reproduction commands are in `README_G212.md`; `g212_validation.json` records validation and `g212_tests.txt` contains the test output.
