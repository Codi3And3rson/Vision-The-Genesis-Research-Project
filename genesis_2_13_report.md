# Genesis G-213 — branching native renewal and the remaining release race

Date: 2026-11-29. Status: complete, negative for schedule-independent protection.

**A new branching gate can reconstruct itself, the core, and the helper, and can protect a complete handoff on some native executions. It does not force that handoff to remain protected.** Complete exploration of two identical packets found premature activity after 13 interactions, including at the next gate-copy entry. Every maximal execution nevertheless terminates after 32 interactions with the whole module restored.

This is a new topology, not another uniform port permutation of G-212 or a permanently inaccessible continuation chain. Its failure narrows this construction; it does not establish that intrinsic continuation control is impossible in the founding mathematics.

## Construction and renewal boundary

The module consists of five Gamma agents: core C and helper H, each with an auxiliary loop, and a three-agent gate tree A/L/Q. A.1 connects to L.0 and A.2 to Q.0. Its seven labelled external ports are C.0, H.0, A.0, L.1, L.2, Q.1, Q.2. The entire tree is the operational blocker and the target of renewal.

Each packet consists of eight Delta agents D/T/K/R/X/Y/Z/W, with these internal wires:

```text
D.2--T.0    T.1--K.0    R.1--K.1    X.1--T.2    Y.1--R.2
```

| Interface role | Incoming packet port | Outgoing packet port |
|---|---|---|
| core | D.0 | W.1 |
| helper | D.1 | K.2 |
| gate root | R.0 | Z.1 |
| left 1 | X.0 | X.2 |
| left 2 | Y.0 | Y.2 |
| right 1 | Z.0 | Z.2 |
| right 2 | W.0 | W.2 |

Successive packets join outgoing to incoming ports of the same role. Their species, internal wires, and all labelled slots are identical, checked exactly. They contain no Gamma replacement gates. Seven passive Gamma anchors close the last interface; each anchor's principal is wired to its own auxiliary, so anchors never interact. They are boundary markers, not gate resources. The prepared packet has three connected components; its eight Deltas are explicit input material, not hidden or unlimited resources.

The primary renewal boundary requires the exact five-Gamma topology at all seven next-input ports, an intact remaining input tail, and an exact partition into the renewed module, that tail, and the seven anchors. Thus it includes cleanup of leftover material. This is an observation only: it never changes wiring, selects a rewrite, or suppresses an active pair. Original-module turnover is recorded separately; all five original module agents are gone at the verified boundary. No unused original module structure supplies the replacement blocker.

Input activity means **any** enabled principal pair involving an agent of the next packet, including its gate-copy R entry. Once the exact boundary has been observed, subsequent input processing may legitimately disturb the module. A history flag records this fact without controlling the run. Safety is checked at every state, including activity that is enabled but never selected before restoration.

## What the tree accomplishes, and what it fails to require

Native Gamma–Delta commutation copies the root and both children. Four Delta–Delta interactions attach the copied leaves through X/Y/Z/W. One tree copy participates in processing; the other becomes the renewed blocker. The processing root annihilates against the service Gamma, after which its two children can meet on their principal ports. Their crossed Gamma annihilation provides two continuation splices:

```text
X.1 <--> W.1     core continuation
Y.1 <--> Z.1     retained gate-root continuation
```

This makes both continuations depend on actual native service interactions. It removes G-212's immediate one-step exposure. But it does not make each splice depend on restoration of the *other* pair of leaves. The final child annihilation tests only its principal connection. Its auxiliary wiring may still lead through unfinished copying Deltas.

Consequently, completing X/W can release the next core while Y/Z restoration is pending. Completing Y/Z can release the next gate-copy entry while X/W restoration is pending. Both are native executions. The blocker is reconstructible, but reconstruction is not a prerequisite of release on every branch.

This reasoning uses the existing interaction-net mechanics rather than adding synchronization. Disjoint active pairs and local commutation are standard properties of interaction nets; see Lafont, *Interaction Combinators*, section 1.2, Proposition 1. They explain why selecting a favorable order cannot turn an independent pending operation into a causal requirement. [Primary paper](https://chorasimilarity.wordpress.com/wp-content/uploads/2024/01/ic-lafont-1.pdf)

## Exhaustive two-packet result

The complete reachable graph has **2,362 states modulo fresh-ID renaming and 9,669 native edges**. Original agent identities, species, port indices, tick, fuel, and next-ID counter are retained. Only fresh identifiers are quotiented. Every active-pair choice is included, including separate edges with the same target. No partial-order reduction, scheduler restriction, or fairness assumption is used.

| Maximal execution class | Number of schedules |
|---|---:|
| Protected exact intermediate renewal, then successful second processing | 4,989,423,772,569,600 |
| Exact intermediate renewal eventually occurs, but premature activity occurred earlier | 4,910,953,587,840,000 |
| Exact intermediate boundary is skipped; premature activity occurs | 21,357,268,165,033,920 |
| **Total** | **31,257,645,525,443,520** |

These are counts of discrete rewrite choices, not probabilities or a model of timing. All classes finish at the same terminal topology. Every maximal execution has 32 events, consumes both packets, and restores the complete module at the final anchors. The graph is acyclic: every edge increases tick by one, and all states were expanded. This establishes termination and final renewal for every maximal execution of this tested finite construction. It does **not** establish that every execution visits the intermediate renewal boundary: the third row explicitly refutes that claim.

The shortest premature prefix has 13 events. No reachable state of smaller depth enables any next-packet interaction. The maximum population is 40, below capacity 256; terminal fuel is 224. Neither host resource guard affects any reachable execution. The exploration's 50,000-state and 64-event guards were never reached.

Because cleanup-inclusive readiness is stronger than exact interface readiness alone, a sensitivity check permits detached leftover material while still requiring the exact five-Gamma labelled interface and intact input tail. Safety still fails on **19,803,267,169,513,920** schedules. The primary negative conclusion therefore does not depend on treating detached old-helper garbage as an unrestored module.

## Preserved counterexamples and constructive witness

Initial IDs: C/H/A/L/Q = 1/2/3/4/5; first packet D/T/K/R/X/Y/Z/W = 6/7/8/9/10/11/12/13; second packet = 14 through 21; anchors = 22 through 28. Fresh agents begin at 29.

Both shortest counterexamples share the first six interactions:

```text
(1,6) (3,9) (4,33) (5,34) (7,32) (8,47)
```

They then choose one of two independent leaf pairs:

| Prefix | Events 7 and 8 | Common final five events | Premature pair |
|---|---|---|---|
| core entry | (10,37), (13,42) | (29,30), (35,51), (45,46), (49,50), (39,43) | (14,48) |
| gate-copy entry | (11,38), (12,41) | same | (17,36) |

At the core counterexample, active restoration pairs (11,38) and (12,41) remain. At the gate-copy counterexample, (10,37) and (13,42) remain. In both, the exact module mapping is absent, the second packet is untouched, and old-helper pair (2,31) also remains. The missing gate ports are a structural defect even if detached helper cleanup is disregarded.

The preserved protected witness reaches exact renewal at event 16 and final renewal at event 32. Each 16-event cycle uses six Gamma–Delta, seven Delta–Delta, and three Gamma–Gamma interactions. The first cycle's resource ledger is 28 initial agents + 24 births − 32 consumptions = 20 agents: five renewed module agents, eight untouched second-input agents, seven anchors. The two-cycle ledger is 28 + 48 − 64 = 12. The blocker is rebuilt by the same native interactions as the rest of the module.

The full graph preserves every counterexample compactly as paths, with a representative parent edge and digest per state. Explicit replay records retain one witness per terminal history class, the shortest general counterexample, and both entry-specific counterexamples. Fresh-ID bijections lift any quotient path to a legal concrete native trace; the live graph itself is never renamed or rewired by the explorer.

## Scope of the conclusions

- **Finite exhaustive verification:** all reachable states, all enabled choices, all maximal executions, termination, exact final renewal, schedule counts, and the 13-event shortest violation for two identical packets.
- **Local structural fact:** the crossed child annihilation does not require all four leaf-restoration operations. The two explicit prefixes exhibit the missing causal dependency. Attaching a longer untouched tail cannot repair this local prefix, so this particular family remains unsafe with additional identical packets.
- **Not established:** an all-schedule safe construction, inevitable intermediate renewal, or a general impossibility theorem for other native topologies. The experiment also does not establish spontaneous emergence or selection of this prepared organization.

No successful all-schedule protection was discovered, so the conditional three-packet success extension was not triggered. Repeating a favorable schedule for three packets would not answer the failed safety requirement. The focused result is that native reconstruction and some protected handoffs are possible here, but full restoration still fails to be a necessary causal predecessor of input release.

## Verification and artifacts

The six focused tests independently reconstruct all graph representatives and replay all 9,669 edges, check explicit species/port bijections fixing original IDs, verify every enabled-pair list, recalculate path counts by forward propagation, replay the preserved witnesses, and exercise fresh-ID invariance and cutoff reporting. The 11 existing kernel/archive tests also pass: **17 tests total**.

The founding kernel SHA-256 remains `67ae1afcbac32ca8d6422c95c331dfda5bba367cda8d6d4cfd2b85b9cec1ace2`. The inherited G-207 manifest and G-208 through G-212 artifact records are checked without running their artifact writers. `g213_validation.json` records the checks, reproducibility results, and hashes.

Reproduce with `python -S g213_explore.py`, then `python -S -m unittest -v test_g213 test_genesis`. The probe only rewrites its two G-213 evidence files. Source files: `g213_topology.py`, `g213_explore.py`; evidence: `g213_graph.json`, `g213_evidence.json`; tests: `test_g213.py`, `g213_tests.txt`.
