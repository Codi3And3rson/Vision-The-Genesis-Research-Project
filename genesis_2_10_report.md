# Genesis G-210 — Native Helper Production Before Input Release

**Result: the new candidate regenerates both proposed loop roles without a helper bank, but exposes the next identical input before either replacement is ready.** All five native orderings up to first release fail the timing requirement. Protected helper renewal remains unproved.

This is a new two-loop architecture. Its proposed helper is a gamma with its auxiliary ports joined, rather than G-209's three-cut collector. Recreating that loop is a structural result; a separate causal control shows that this helper does not actually protect readiness in the new design. No regeneration of the functional G-209 collector is claimed.

## Candidate and contract

The initial module contains two gamma loops, labelled core `C` and helper `H`. Every input packet contains only two deltas, `D,T`, with this same indexed interface:

```text
internal wire: D.2 — T.0
core entry:   D.0       core continuation:   T.2
helper entry: D.1       helper continuation: T.1
```

Initially `C.0` meets the first core entry and `H.0` meets the first helper entry. Each packet's continuations connect to the corresponding entries of the next identical packet. The final continuations meet passive anchors. There are two functional gammas initially, independent of sequence length; every packet agent is delta. Anchors remain passive and are excluded from module matching. No gamma helpers are stocked in the stream.

Both packet agents are consumed as fuel. There is no separate product output. The two entry ports are part of the declared packet interface; they are not host attachment operations during execution.

At every later input's first enabled state, the exact two-loop module must already occupy the labelled core/helper boundary. Both role agents must be newborn. The remaining live graph must consist exactly of untouched current/future packets and fixed anchors. Matching only a newborn species or a selected core projection is insufficient. Every transition after initialization is the unchanged `Universe.rewrite` operation.

## Native production succeeds; release protection fails

A completed isolated cycle contains two gamma-delta commutations, one gamma-gamma annihilation, and two delta-delta annihilations. All eight complete orderings finish after five events with two native-born gamma loops at the correct labelled exits. The complete module matches, both original role agents are gone, and no unexplained material remains.

However, the commutation involving `T` places the newborn core principal directly against the next `D` principal. The new core and helper still have auxiliary connections through the commutation square; their loops are not yet restored. Thus creating the replacement agents also releases the next input too early.

| Probe | Retained executions | Finding |
| --- | --- | --- |
| One isolated packet | 8 complete paths, 5 events each | Exact native return of both loop roles. |
| Three packets, stop at first later-input exposure | 5 exhaustive prefixes, lengths 2, 3, 3, 4, 4 | Zero ready releases; both replacements are newborn but unready. |
| Helper interaction disabled initially | 2 release prefixes, lengths 2 and 3 | Release still occurs while the original helper remains untouched. |
| First input blocked initially | 1 terminal path, 0 events | No later release or native activity. |
| Three packets, deliberately delayed consumption | 1 legal path, 15 events | Exact returns after events 5, 10, 15; premature enabled states remain after events 4 and 9. |

The shortest counterexample is `[(1,3), (4,14)]` in the retained three-packet graph. After event two, input delta 5 is enabled against newborn core 18. Newborn helper 17 is also attached at its intended boundary, but neither replacement has its auxiliary loop. The hypothesis fails at this state regardless of which interaction the scheduler selects next.

The exhaustive prefix probe stops at first exposure, including a ready exposure if one existed. It does not select only failing branches. Since every first-release branch already violates the contract, enumerating all subsequent three-packet schedules would not change the negative conclusion.

## Causal control and resource accounting

In the helper-disabled control, the initial `H.0—D.1` wire is replaced by two inert capped connections during preparation. No live run is rewired. The next input still becomes enabled in both possible prefixes. The old helper's annihilation therefore disposes of a sibling gamma; it is not a necessary barrier to release. The name "helper" does not establish a readiness function.

The isolated cycle has the ledger `6 initial + 8 born - 10 consumed = 4 final`: two regenerated roles plus two anchors. The chosen three-cycle path has `10 initial + 24 born - 30 consumed = 4 final`. The exact core/helper maps at events 5, 10, and 15 are `(18,17)`, `(26,25)`, and `(34,33)`. Each pair is native-born. These returns demonstrate repeatable topology under a legal chosen ordering, while its recorded premature enabled states prevent a readiness claim.

The next useful design must make input release depend on completion of helper reconstruction and must restore that dependency as part of the module. Here, direct continuation from `T` exposes the next entry during commutation. A different continuation or handshake topology is needed; favorable scheduling cannot satisfy an enabledness requirement.

## Focus and verification

The probe retains **76 event records**: 40 isolated-cycle records, 16 first-release records, 5 helper-disabled records, and 15 chosen-witness records. Shared prefixes are counted more than once. Complete explorations have an eight-event/128-prefix bound; no bound is reached. The full three-packet interleaving space is not enumerated, and no general impossibility theorem is claimed.

The implementation reuses the existing exact interface matcher and native-event helper. Seven focused tests and eleven existing kernel/archive tests pass. Evidence reproduces byte-for-byte, the founding kernel hash is unchanged, and recorded inherited artifact hashes match. `g210_validation.json` records those checks; `README_G210.md` gives reproduction commands. No general audit framework or topology sweep was added.
