# Genesis G-209 — Identical Inputs and Readiness-Protection Renewal

**Result: identical inputs support safe repeated core regeneration in this candidate, but its readiness protection is supplied by prepared helpers. Whole-protector self-renewal is not demonstrated.** Three identical packets complete on all eight native schedules. At both reuse boundaries, the complete core/helper shape depends on an untouched original helper. A uniform two-delta variant fails readiness after two events. The founding kernel is unchanged.

## Contract

Each packet must have identical species, indexed internal wiring, and named boundary roles, modulo agent IDs. Input two and input three must become enabled only when the receiving core is an exact copy of its initial template. For the stronger requested result, the complete core plus readiness helper must also be restored at the corresponding labelled interface, without using unused original support. These checks apply to every enabled state, even if a scheduler could postpone consumption.

All inputs and passive endpoints are connected before execution. Every subsequent transition uses the unchanged native rewrite function. Input supplies are allowed; a collector supplied for each future cycle is explicitly counted as prepared protection, even when packaged inside an input.

## Minimal identical-packet candidate

The core is gamma `C` with its auxiliary ports joined. Each packet contains delta `D` and gamma `H` with exactly these internal wires:

```text
D.1 — H.2
D.2 — H.0
entry = D.0; continuation = H.1
```

The core principal meets the first entry. Each continuation meets the next entry; the last meets a passive tail anchor. The three packets are exact copies. This two-agent packet has **no separate output boundary**: both agents are consumed as fuel. It therefore differs functionally from the bare-delta output-producing controls.

Each cycle has three native events. Core/input commutation creates two deltas and two gammas. Delta cleanup and annihilation of one newborn gamma with `H` may occur in either order. Only after both does the surviving gamma become a loop connected to the next input. The next packet cannot start between those two cleanup events.

This uses the familiar local principal-port rewrite mechanics rather than claiming a new interaction-net calculus. The relevant additional requirement is readiness at intermediate states, which endpoint confluence alone does not establish. [Lafont, *Interaction Combinators* (1997), Section 1.2](https://chorasimilarity.wordpress.com/wp-content/uploads/2024/01/ic-lafont-1.pdf).

## Results and the hidden support supply

| Construction | Retained execution | Result |
| --- | --- | --- |
| Three identical delta/gamma dimers | All 8 complete paths, 9 events each | Core ready at both reuse boundaries; whole-protector renewal fails. |
| Same dimers, first interaction blocked | 1 terminal path, 0 events | No later input is enabled. |
| Three identical delta/delta dimers | 2-event counterexample prefix | Input two is enabled against an unrestored gamma. |
| Gamma loop with three bare delta tokens | 1-event counterexample prefix | Direct continuation exposes input two before cleanup. |
| Epsilon core with three bare delta tokens | 1 complete path, 3 events | Atomic one-agent renewal succeeds; this control has no nontrivial gamma readiness protector. |

The positive-looking dimer result admits two descriptions of the same graph. If the module contains only `C`, its loop regenerates and the packet supplies `H`. If the module includes all readiness support, its two roles are `C` and `H`; future helpers then constitute a prepared support bank.

The latter interpretation is checked using the existing exact labelled-interface matcher. The complete template includes four slots: core principal to current `D.0`, helper ports 2 and 0 to current `D.1` and `D.2`, and helper port 1 to the next entry. All components and cuts are included.

In the retained three-packet graph, the original core/helper IDs are `(1,3)`. After event three, the matching roles are `(11,5)`; after event six they are `(15,7)`. Core IDs 11 and 15 are newborn. Helpers 5 and 7 were present initially and have not participated in an interaction. Thus structural matching alone gives a misleading appearance of renewal. Excluding those reserved helpers leaves only one eligible agent for a two-agent module at each boundary: a deficit of one, even before demanding the correct wiring.

Each complete candidate path has the material ledger `8 initial + 12 born - 18 consumed = 2 final`. The final agents are the regenerated core and passive tail anchor. All three original helpers have been consumed; no helper remains to protect another cycle.

Changing every helper to delta makes the packets uniform without supplying a gamma collector. However, the native prefix `[(1,2), (3,12)]` enables input 4 against gamma 15 while that gamma's auxiliaries are not joined. One reachable counterexample is enough to reject schedule-independent readiness for that variant; its remaining schedules need not be explored.

## Scope and next useful experiment

G-209 closes G-208's unequal-input loophole for a small candidate and shows why identical packets alone do not establish protection renewal. **Zero of eight complete candidate paths satisfy the whole-protector, no-reserve requirement.** This rejects the tested construction, not every possible native protocol. The epsilon control also prevents interpreting the result as a general impossibility of atomic native renewal.

The next useful candidate must reconstruct the helper role from native-born material before the next input is enabled. Removing the later prepared helpers and obtaining a blocked graph would not count as success; putting replacements inside each packet would not resolve the support deficit. A new topology or handshake is needed, with every required support role included in the template and any packet material declared explicitly.

The probe retains **78 event records**, including shared prefixes repeated across paths. It uses three packets, a 12-event/128-prefix bound for complete explorations, two short falsifying prefixes, and the existing interface matcher. No bound was reached. Seven focused tests plus eleven existing kernel/archive tests pass. Evidence regenerates identically, and inherited G-207/G-208 artifact hashes remain unchanged. See `g209_validation.json` and `README_G209.md`; no general audit framework or broad topology search was added.
