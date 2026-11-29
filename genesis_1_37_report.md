# Genesis 1.37 — G-137: Native Constructor Precursor and Ancestry-Resolved Assembly

## Research question and result

Can a connected precursor construct two independently bounded recurrent organizations using native births, rather than only releasing two complete preloaded cores? Yes, in a restricted, externally prepared three-event construction. A mixed interaction creates four agents; two newborn agents participate in separate annihilation gates, while the other two survive in distinct daughter cores. Both gates must be consumed before the designated three-event assembly is complete. The smallest retained example begins with 26 agents and produces two 12-agent cores of G-136 variant 264. No rules, controller, population cap as a regulatory device, or graph edits are introduced after initialization. The resource geometry is still externally encoded; this is not self-reproduction, and the constructor has not been shown to be a recurrent parent or to transmit a self-generated genotype.

## 1. Inverse construction

The original binary mixed rewrite consumes one gamma and one delta, creates two deltas p,q and two gammas r,s, and adds indexed auxiliary connections p1–r1, p2–s1, q1–r2, q2–s2. The four newborn principals inherit the four old auxiliary endpoints. Given an intact indexed square, its inverse can be used by the **initialization-time search** to compress it into a mixed active pair. The four principal links, including internal principal feedback and free ports, are translated into auxiliary links of that pair. Forward replay independently verifies the exact agent/port correspondence. This inverse is not a new native rule and is never applied during execution.

First, all five G-136 core minimum states were checked for an immediate mixed-square inverse: none contained one. A single-core two-event search tried 7,944 oriented gate insertions (1,680 each for parent, 72, 278, 371; 1,224 for 264). Three precursors were found (parent, 72, 264). Each starts at its respective minimum population, differs in indexed-port topology from the target, constructs four agents, and consumes one of those births in a gate. Three newborns survive in the target. No claim is made that these single-core roots are outside their target recurrent communicating class.

For two-core assembly, combine two minimum states (15 unordered pairs with replacement). Insert a first annihilation gate across one wire from each core. If one gate agent's auxiliary ports attach to appropriate opposite-species auxiliary ports in the two cores, insert a second gate across their remaining auxiliary links. These two gate agents and the two opposite-species resource agents may form an intact indexed square. Compress this square during initialization. In forward execution a single native mixed interaction recreates all four agents, enabling the two same-species gate pairs. Each gate contains exactly one newborn and one original agent. The two surviving newborns are in different daughter cores. Both gate orders were independently replayed with the exact expected indexed wiring and labels; no target graph changes are made after initialization.

## 2. Survey and verification

| Measurement | Result |
|---|---:|
| Core-pair classes | 15 |
| Oriented first gate placements | 49,968 |
| Targeted second gate square incidences | 5,872 |
| Canonically distinct prepared roots within pair class | 1,736 |
| Retained sampled roots | 60 (four per pair) |
| Delayed assembly trials | 480 |
| Nonconstructor steps before assembly completion | 7,444 |
| Postcompletion interactions | 61,440 |
| Exact indexed graph comparisons at and after completion | 61,920 |
| Independent reference gate-order replays | 120 |
| Product maxima attained | 15/15 |
| Peak attainment interactions (excluding construction) | 2,010 |
| Additional standalone random steps | 4,096 |
| Selector designs / input branches | 4 / 8 |
| Selector postcompletion interactions | 16,384 |
| Regression tests | 48/48 |

Counts of distinct roots are deduplicated by exact port-indexed canonical topology separately within each core-pair class; uniqueness across classes is not asserted. All qualifying candidates in the enumerated class were verified by forward native rewrites in both gate orders. The independently retained 60 were also checked for the connected-component sequence 1,1,1,2 in both orders. The survey is exhaustive only over the coded first-gate orientations and targeted second-gate completion pattern applied to the selected minimum states, not arbitrary constructors. The delayed runs randomly choose among currently enabled pairs for up to the chosen delay budget, then deliberately complete the pending constructor events. A separate copy of the daughter product executes each nonconstructor interaction by explicit correspondence; birth IDs are aligned even if unrelated events advance the native ID counter. The final states are compared port for port, and the same comparison is repeated after each subsequent step. These experiments are corroboration, not the basis of the universal bound.

## 3. Shared birth across independent organizations: structural theorem

A mixed rewrite cannot itself split a connected component: its four newborn agents form a connected K2,2 auxiliary square, and all external incidences of the consumed pair attach to that square. Moreover a direct wire between two surviving agents cannot be removed by a rewrite of other agents. Thus if surviving newborn agents from one mixed event eventually inhabit different disconnected components, they cannot be opposite species (they would be adjacent in the birth square). Any three of the four newborns induce a connected subgraph. Consequently at least two of the four newborns must have been consumed; if two survive in separate components they must share a species. The construction attains this lower bound on consumed newborns: exactly two are consumed by the gates and two survive, one per daughter. This establishes common **event ancestry**, not genotype copying. The two original gate partners and original mixed pair are consumed as well.

By component locality, the separated product cannot return to the connected precursor. This is a genuinely transient connected construction, not an alternative phase of a single connected recurrent communicating class. It does not prove the absence of latent, pre-encoded resource subgraphs in the precursor. The target structures are specified in advance by the inverse search.

## 4. Universal bound and nontermination (finite-prefix transfer lemma)

Let a root R reach a target P via a finite legal trace C with signed population changes w(e). Suppose every finite execution from P has population in [L,U] and no reachable terminal state. Under the native persistence and diamond/event-cofinality results established earlier, any finite legal execution E from R can be extended by the missing residual events of C to a common descendant reachable from P. This follows by commuting a pending enabled interaction past other disjoint active interactions, deleting matching residual occurrences when already executed, and inducting along C. Each original C occurrence is either already executed in E or executed once in the completion. This assertion is about event identities, not just phase occurrence counts. If E' is the common descendant, then

N(E) = N(E') - sum_{e in C missing from E} w(e).

Thus universally N(E) <= U + sum_{e in C, w(e)<0} |w(e)|. A reachable terminal E would have no pending residual and would already be reachable from P, contradicting nontermination there. With sufficient resources, every maximal execution is infinite. Under weak fairness the finite construction is eventually completed (the initial mixed pair persists while pending, and the newly enabled gates persist until consumed); this need not occur on an unfair infinite execution. Bounds are independent of fairness.

For the three-event construction C=(+2,-2,-2), the two gate events causally require the mixed event. If the mixed event is missing from E, all three are missing and their sum is -2. Otherwise the remaining sum is nonpositive. Therefore N(E)>=L and N(E)<=U+4. The lower bound is exact because the target is initialized at the minimum state of each core. The exact daughter-product maximum U is reachable after construction (all 15 demonstrated); the root's exact maximum is not asserted. For the double reduced core, L=12+12=24 and U=52+52=104. Every execution from the 26-agent root therefore stays in [24,108]. The three-event reference trace gives populations 26,28,26,24 and component counts 1,1,1,2. Newborn IDs 31,32 are consumed by gate interactions; 33,34 survive. The standalone replay attains 104 in 76 additional native interactions and samples 4,096 random steps with peak 70. These numerical statements refer to the mathematical system with adequate capacity/fuel.

## 5. Native selection of a constructed product

Use a G-136 selector gate on two undisturbed resource wires in the first core of a parent+reduced-core construction. The two initial species assignments have identical indexed wires and differ only in the two selector agents (delta versus gamma). Both branches run the shared mixed birth, two assembly annihilations and the selector annihilation through the original kernel. In each of four tested designs the output is exactly the original or a chosen G-135 rewired root, together with the unchanged reduced core. The chosen mutant root reaches its previously certified bounded recurrent behavior. The four-event prefix has three annihilations, so the same lemma gives a conservative prepared-root ceiling equal to the previously certified output bound plus six. For the gamma branches the output bound includes the prior transient mutant-root bound, not merely its recurrent entry maximum. Each branch was sampled for 2,048 subsequent interactions.

| Selector | Delta recurrent product ceiling | Gamma recurrent product ceiling | Gamma prepared-root ceiling (conservative) |
|---|---:|---:|---:|
| 72 | 128 | 132 | 194 |
| 264 | 128 | 112 | 164 |
| 278 | 128 | 126 | 214 |
| 371 | 128 | 132 | 204 |

All delta prepared-root ceilings are 134. Variant 264 includes its permanently passive agents in the unreduced selected output, as in the G-135/G-136 selector certificates. This demonstrates a one-bit persistent structural input combined with actual newborn-mediated assembly. It does not establish that the bit is generated by a parent, copied into a daughter interface, or inherited across generations.

## 6. Limitations and next objective

The inverse solver, minimal core representatives, gate geometry, sample sizes, random seeds, and delay/replay lengths are research choices. No autonomous recurrent constructor, resource-independent daughter blueprint generation, net organizational amplification from one already independent parent, or self-reproduction is demonstrated. The lower bound is exact and the upper bound is conservative for prepared roots; the independent product's extrema are exact. No universal enumeration of all native constructors or exact transient root maxima was performed. The prefix transfer proof depends on the earlier native residual-event/commutation theorem. External peer review is outstanding. G-137 tests are ten new tests plus the 38 inherited tests, all passed. No inherited file has been edited.

**Next objective — G-138: Endogenous Constructor Signals and Multistage Assembly.** Investigate constructing the selector agents through earlier native interactions, transferring a persistent structural distinction to a second assembly stage, increasing the share of newborn-derived daughter structure and searching for an independently renewing parent coupled to a resource-consuming constructor. Require actual native construction, ancestry and unrestricted population certificates; distinguish parent-dependent inheritance from externally prepared input.
