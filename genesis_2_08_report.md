# Genesis G-208: Can readiness protection renew itself?

**Result: the tested native gate protects the next input, but does not renew its support.** A small material-producing variant fails the readiness condition. These are negative results for two concrete candidates; self-renewing protection remains open. The kernel and every file covered by the G-207 manifest remain unchanged.

G-207 exposed the distinction that motivates this experiment: a one-agent gamma loop can regenerate, yet the next delta input can become enabled before that regeneration finishes. A favorable scheduler can delay consumption, but that does not make the interface ready whenever consumption is possible. G-208 therefore asks whether local circuitry can enforce readiness and restore its own protection without a bank of gates prepared for future inputs.

## Use the known mechanics as a map

Lafont's interaction combinators already supply the relevant framework: interactions at principal ports, local replacement preserving the external interface, and strong confluence under the interaction-net rule conditions. We use those established mechanics to guide the construction, rather than treating them as new discoveries. [Lafont, *Interaction Combinators* (1997), Section 1.2, Proposition 1](https://chorasimilarity.wordpress.com/wp-content/uploads/2024/01/ic-lafont-1.pdf).

The experimental requirement is stronger than agreement of final results: **at every reachable state where input two is enabled, its partner must already be a gamma with its two auxiliary ports joined.** Confluence alone does not establish that intermediate-state property. This probe checks the actual Python reductions; it does not supply a formal equivalence proof between the kernel representation and the published calculus.

## Small, decisive experiment

The candidate module has four agents: a gamma loop core, one gamma collector, and two gamma gate agents. Two delta inputs and passive anchors complete the initial graph. There is one gate, with no spare bank. After preparation, every transition is an unchanged `Universe.rewrite` call; there is no external rewiring, reset, or agent insertion.

The collector meets the product of the first core interaction. Its connections allow the gate pair to become active only after the core's delta cleanup. Gate annihilation releases the next input against the restored loop and connects two passive acknowledgement endpoints.

Three baseline graphs are explored through every enabled-pair choice to a terminal state. The material-producing repair needs only one counterexample prefix.

| Candidate | Retained paths | Observation |
| --- | ---: | --- |
| Direct continuation, no gate | 2 complete, 4 events each | Input two is enabled after the first event, before the loop is ready. |
| One gamma-gamma readiness gate | 2 complete, 6 events each | Input two is first enabled after event four, against a ready loop, in both schedules. All three support agents have been consumed. |
| Same gate, first interaction blocked | 1 complete, 0 events | No gate release or second-input interaction. |
| Change one gate member to delta | 1 counterexample prefix, 4 events | Gate commutation produces material but immediately enables input two against a gamma whose auxiliary ports are not joined. |

There are **20 retained baseline event records plus a four-event repair prefix**. Shared prefixes occur in multiple paths, so this is not a count of distinct graph transitions. Exploration stays within the declared small bounds; the repair is not an exhaustive search over alternative designs.

## Why the successful gate does not renew

At the first release of input two, only **one** live agent remains outside the original inputs and passive anchors. Recreating the defined four-agent module therefore has a deficit of **three agents**. After the second input completes, only two eligible agents remain, still two short. This is a generous upper bound: even newborn output agents are allowed to count as potential module material. It already rules out restoration without needing another graph matcher.

Each protected path has the ledger `10 initial + 8 born - 12 consumed = 6 final` agents. Native commutation can create agents and annihilation can remove them; local wiring discipline is not conservation of agent count. All original collector/gate agents are consumed, and no replacement protection remains at release.

The mixed gamma-delta gate has enough eligible agents to evade that counting obstruction, but its four-event counterexample violates readiness. Enough material alone would not establish correct species, wiring, boundary roles, or renewal.

## Scope and next hypothesis

**The two input packets have different surrounding protocols.** Input one's auxiliaries attach to the collector/gate, while input two has passive output/tail endpoints. This is a readiness and support-material probe, not a demonstration of two identical service cycles or of the complete G-207 interface contract. It reuses the loop control; it does not establish reuse of the sampled G-204 modules. Neither negative result proves that every native design must fail.

The next useful candidate must specify the same input/output boundary contract on successive cycles and reconstruct the collector/gate as part of the module before releasing the next input. Any material supplied by an input must be counted explicitly. A prepared gate attached to each future packet would simply move the gate bank into the input stream. The present results reject the single annihilating gate and this one commutating repair as solutions to that stronger requirement.

Validation remains small: five focused probe tests and eleven existing kernel/archive tests pass. The evidence reproduces byte-for-byte, the kernel hash matches the founding version, and all 2,942 entries of the G-207 manifest match. The files are `g208_probe.py`, `test_g208_probe.py`, `g208_probe.json`, and `g208_validation.json`; reproduction commands are in `README_G208.md`. No new general audit framework was added.
