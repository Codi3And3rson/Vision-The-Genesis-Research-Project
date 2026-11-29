# G-214 local obstruction analysis

These notes concern the G-213 motif and the exact cleanup-inclusive renewal contract. They are not an impossibility theorem for interaction combinators generally.

## A cleanup operation with no boundary cannot acknowledge completion

Let a reachable native net split as `R disjoint-union N`, where R is retiring material with no wire to N. Suppose the exact renewal boundary requires R to disappear. Native rewrites in N cannot inspect R. If a sequence of rewrites in N enables a future-input principal pair after R is erased, the same sequence enables that pair with R still present. A terminating R cleanup can be postponed until afterwards. Therefore the following combination is impossible from this state: necessary cleanup of R, possible continuation in N, and safety on every native schedule.

This statement is about mathematical interactions with inactive host resource limits. Budget exhaustion or population limits are not completion signals. In the concrete Gamma-Gamma cleanup below there are no births, so even fresh-ID allocation in N is unaffected by postponement.

## The two-loop/header motif creates exactly that obstruction

Preserve these initial wires from G-213:

```text
C.1--C.2       H.1--H.2
C.0--D.0       H.0--D.1
```

C/H are Gamma and D is Delta. The remainder attaches only through D.2. Following the kernel's Gamma-Delta interaction, name the newborn Deltas p/q and newborn Gammas r/s. The core auxiliary loop places p.0 against q.0. The helper principal is against r.0. The newborn s.0 is connected to the former D.2 context.

Choose the p-q Delta annihilation. Its parallel auxiliary splices close both r and s auxiliary loops. H-r is now a disconnected active pair of two Gamma loops; s is a Gamma loop at the original D.2 continuation. Erasing H-r has no effect on the remaining net.

For the two-packet G-213 IDs, the exact prefix is `(1,6), (29,30)`. Its active pairs are `(2,31), (3,9), (7,32)`. Agent 2 is wired only to agent 31 and itself; agent 31 is wired only to agent 2 and itself. Agent 32 has its auxiliary loop and principal connection to T=7. This was checked with the unchanged `Universe.rewrite` implementation.

This obstruction is independent of all downstream gate/leaf rewiring. Any candidate retaining this initial two-loop/header motif must change the contract, lose protected liveness, or fail safety. G-214 must instead alter the motif so retiring-helper cleanup retains a nonempty connection to unfinished restoration and release.

The same conclusion can be phrased by commuting a claimed protected witness. The p-q principal pair persists until its own annihilation, and H-r principal contact also persists. If H-r is cleaned first, the two disjoint rewrites commute. Put p-q first; H-r is then detached and its cleanup commutes with every remaining external event, including the event exposing a future input. Move it after that exposure to obtain a counterexample. This argument assumes the candidate actually needs to retire the old helper at its exact renewed-module boundary, as G-213 does.

## Separate leaf-branch obstruction

G-213's final processing-child Gamma annihilation produces two auxiliary splices: X.1--W.1 and Y.1--Z.1. Their principal interaction is enabled by the service-root path without requiring all four leaf Delta annihilations. Completing X/W can therefore expose the core while Y/Z still separates the renewed gate from two interface ports. Completing Y/Z can expose the gate-copy entry while X/W remains. These are the two preserved 13-event counterexamples.

A Gamma annihilation checks only its principal connection. Restoring wires incident to its auxiliaries is not automatically a prerequisite. Necessary convergence therefore has to be in the causal construction of that principal connection, or in a common continuation path whose completion requires all restoration branches. Merely placing additional independent blockers alongside the two output splices does not create that dependency.

One concrete point for a convergence attempt is the service Gamma's auxiliary closure: in G-213 it helps connect the two processing children at their principal ports. If that closure necessarily depended on both leaf branches and retiring-helper cleanup, the final child interaction could inherit those prerequisites. The present core/helper loop motif prevents the cleanup prerequisite, so it must be addressed first. This is a design condition, not a verified successful topology.

More precisely, with G-213's four current-side endpoints fixed, release after the processing-child event S has the two conditions `S and X and W` and `S and Y and Z`, where each leaf letter denotes its Delta annihilation. Full attachment requires all four. If S happens before all four leaves are complete, at latest the third completed leaf opens one channel while the fourth is pending. Protected first-cycle executions therefore need all four leaf events before S; they also need old-helper retirement before S. G-213 enables S without those five prerequisites.

New helper restoration is already partly converged: Gamma 52 has its auxiliary loop and next-input attachment in both 13-event witnesses. Its K-copy Delta closure (49,50) is a prerequisite of S. Gamma 48's core loop is similarly restored by T-copy Delta closure (45,46). The missing requirements are complete gate/interface attachment and retiring-helper disposal, not an absent newborn helper loop.

## Coupling the two original Gamma loops directly

There are only three perfect matchings of C.1/C.2/H.1/H.2 when their principals retain the same D header connections. Besides the separate loops above, the two alternatives are:

| Initial auxiliary wiring | After C-D commutation, then H-r Gamma annihilation |
|---|---|
| C.1--H.1, C.2--H.2 | p.0--q.1 and q.0--p.1 |
| C.1--H.2, C.2--H.1 | p.0--p.1 and q.0--q.1 |

Here p/q are again the newborn Deltas, and p.2/q.2 connect to the remaining newborn Gamma's auxiliaries. The first case is a mutual principal-to-auxiliary cycle, the second two self-cycles. Neither can be consumed by any native future execution.

General local invariant: if every principal of a nonempty set F is connected to an auxiliary of an agent in F, no first interaction can consume an agent in F. Before such an interaction, outside rewrites cannot alter any of these internal principal edges. Hence F persists forever. These two coupled-loop alternatives cannot recover the original all-Gamma module with exact resource partition, regardless of later gate behavior.

This excludes the three-matchings family with the fixed header and unchanged Gamma module shape. It does not exclude a redesigned module containing different active interfaces or species.

There is no general no-go from the final annihilation's four auxiliary endpoints alone. Two continuation channels fit those endpoints, and the principal contact could in principle accumulate many earlier causal dependencies. The precise obstruction is missing or frozen connectivity in the examined motifs, not a universal bound on native causal convergence.
