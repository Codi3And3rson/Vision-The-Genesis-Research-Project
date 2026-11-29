# Genesis Seed 0.42 — G-042: Public-History Addressing and the Single-Contact Dock Boundary

## Abstract

**Positive but host-dependent:** The five-agent native-born gate bank of G-041 admits an **open-loop external address schedule**. A small FIFO controller derives the numeric identity of the next physical input gate using only (a) the agreed initial seed labels, (b) the ordered public gamma/delta input history, and (c) the kernel's deterministic allocation conventions. The controller does **not search the current net** for available gates, select by live graph topology, or query the connected component to decide where to contact. After every contact, the original six native interaction-combinator rules perform all net mutations. In all completed surveyed paths, an independent *post hoc* graph audit confirms the shadow queue exactly matches the accessible native-born delta gates.

This is a **host-side virtual-address protocol**, **not** a native router, fixed physical dock, or autonomous renewable interface. Every input packet is host-manufactured and the host contacts the calculated, history-dependent agent ID. The root observer still stores only the first input. The pool can be exhausted by delta messages. Numeric addresses are fragile under agent relabeling or changes to allocation order.

**Negative under a clearly defined physical protocol:** A **single fixed free port** of a quiescent net cannot both accept an indefinitely repeating one-wire external input contact *and* natively update persistent internal state at that port under the unchanged rules. Principal-to-principal contact consumes the original gate agent. Auxiliary-port contact does not itself create a principal–principal active pair involving the existing net. Even if a preactivated packet rewrites internally, no initially quiescent seed agent can enter an active pair across its sole auxiliary contact; when that port becomes free again, the seed's internal subgraph remains unchanged. The conclusion is confined to the one-wire, quiescent, same-physical-port interface contract, **not** all possible native interaction-net communication protocols.

## Reproduction

Python standard library only, from the extracted package:

```bash
python -m unittest -q test_g042
python g042_verify_package.py
python g042_verify_package.py --full
python g042_address.py
python g042_boundary.py
python g041_verify_package.py
```

The independent verifier checks the entire G-042 release manifest, all inherited G-041 file hashes, all 120 inherited G-037 Python modules, the original founding kernel hash and native-rule event replay. `--full` also recalculates the new bounded surveys and traces from source.

## Native gate-address arithmetic

The G-041 seed contains precisely five agents, with the original initial input gate at numeric ID `1` and the next allocatable ID `6`. At each stage the host supplies the **same three-agent G-040 packet**, which consumes the next three numeric IDs. Define `c` as the next allocatable ID immediately *after* manufacturing that input packet but *before* native rewriting. The FIFO is initially empty.

| Contact stage | Input | Number of new IDs allocated by native rewrites | New available delta gate IDs appended to the FIFO |
|---|---|---:|---|
| First | Gamma | 4 | `c, c+1` |
| First | Delta | 8 | `c+5` |
| Later | Gamma | 8 | `c+4, c+5` |
| Later | Delta | 0 | None |

The first contact always uses gate ID `1`. Every later contact consumes the **oldest queued gate ID**. The FIFO is updated using the public input symbol and arithmetic alone. If the queue is empty before a later contact, the protocol must stop; it may not invent a gate or rewrite a connection externally.

The formula depends on this **exact packet geometry, symbol alphabet, initial labeling, native allocation order and unchanged kernel**. It is experimentally confirmed for the documented family and not asserted as a general theorem of interaction combinators. The native-inference engine necessarily examines active pairs to execute rewrites; this is computational evaluation, not an *external gate-selection* graph search.

### Worked three-stage schedule

| Public history after contact | Contacted gate ID | Newly allocated native IDs | Available FIFO after contact |
|---|---:|---|---|
| `G` | 1 | 9–12 | 9, 10 |
| `GG` | 9 | 16–23 | 10, 20, 21 |
| `GGD` | 10 | None | 20, 21 |

The controller can derive these values without reading the live wire graph. Independent validation observes the actual G-041 bank only after computing the next address, never to influence it.

### Bounded results

| Measurement | G-042 result |
|---|---:|
| Consecutive gamma inputs completed from one five-agent seed | 100 |
| Quiescent agents at the end of the hundred-input witness | 499 |
| Available native-born gates at end of that witness | 101 |
| Native rewrites in the hundred-input witness | 301 |
| Complete 8-input binary histories | 110 / 256 |
| Completed 8-input histories with another gate available | 105 / 256 |
| Distinct fixed-root readouts across completed 8-input histories | 2 |
| Deterministic/min, max, and seeded-random scheduling checks | 248 |
| Bounded scheduling outcomes disagreeing with G-041 completion | 0 |

All compared min-scheduler native states match the inherited G-041 implementation exactly, including each complete final-state digest. The 248-condition probe includes *all* words of lengths one through five under min, max and two seeded-random schedulers. These scheduling results are bounded evidence, not a general proof of label stability or confluence.

A relabeling control changes the numeric name of the first free gate, without changing the circuit up to the chosen relabeling. The hardcoded address plan then starts with the wrong numeric target. This falsifies any claim that these particular integers constitute an **intrinsic, name-independent logical address**.

## Single-contact physical dock theorem

**Assumptions.** An initially quiescent interaction net `S` is composed of agents with no principal–principal active pairs. One physical contact port `(r,i)` on a surviving designated seed agent is initially free. Each external message is manufactured by the host and makes exactly **one new wire** between that port and its own separate packet `P`; no other original-seed edge is externally edited. After contact, all graph changes are from the founding `Universe.rewrite` rules. Each message stage is considered complete when computation has reached quiescence. To reuse *the identical physical port*, the same port must be free again before the next contact.

**Case 1 — the free seed contact port is principal (`i=0`).** A packet attached through an auxiliary port cannot produce a new principal–principal pair at the contact. A packet principal attached to that seed principal forms an active pair, and an eventual native rewrite **consumes both original participants**. The original physical principal is no longer present to accept the next message. Without consumption, the contact wire remains occupied and is not available for the next message. Thus under this protocol, a causal same-agent principal dock cannot be recycled while that exact agent survives.

**Case 2 — the free seed contact port is auxiliary (`i>0`).** A packet contact to `(r,i)` can never itself be a principal–principal active pair. Suppose, inductively, no original `S` agent has yet participated in a native rewrite. All original `S` principal edges then remain as they were, except that the **new single cross-boundary edge** is attached at an auxiliary port. Because `S` began quiescent, no original agent forms an active pair. Any rewrite may consume packet agents and create other new packet-derived agents that attach to `(r,i)` but cannot consume an original `S` agent across this auxiliary connection. The invariant persists by induction. All seed-to-seed edges and seed agent symbols survive unchanged. If `(r,i)` becomes free again, the original seed subgraph has returned to exactly its previous connectivity and symbols. If it remains occupied, no new one-wire contact is possible there. In neither case is an internal seed-memory transition established with repeatable same-port contacts.

**Scope and exceptions.** This theorem does not cover concurrent computation in a nonquiescent seed, a preinstalled ongoing active-pair mechanism, a protocol with **multiple external contact edges**, a dynamically substituted logical receiver/gate, host reconnection/reset, or richer external boundary operations. Pre-activated packets may cause packet-local native rewrites but do not circumvent the one-port invariant. It also does not deny the existence of active computation in other parts of the universe.

## Exhaustive restricted auxiliary-packet probe

A fixed *free auxiliary* port on a connected, quiescent three-agent test seed was examined with a variable gamma/delta packet agent and **two gamma/delta helpers**. All **764 labeled partial matchings** of the eight remaining noncontact packet ports were examined for each of four helper-symbol pairs: **3,056 distinct fixed packet designs**, each tried for both input values. This includes preactivated packet-pair configurations (explicitly marked as non-dormant) and otherwise dormant packets. Some configurations become invalid under the bounded rewrite horizon or topology rules.

| Metric | Count |
|---|---:|
| Two-symbol packet designs examined | 3,056 |
| Designs valid in both branches | 2,752 |
| Individual valid branch trials | 5,504 |
| Valid preactivated packet trials | 1,216 |
| Valid initially dormant packet trials | 4,288 |
| Trials with native packet rewrites | 1,216 |
| Trials where the fixed auxiliary dock became free again | 196 |
| Trials with both native rewriting and port release | 196 |
| Designs where both symbols released that same port | **0** |
| Trials that changed any original seed agent or seed-internal edge | **0** |

The zero is complete **for this deliberately restricted packet family** and is supplemental to, not the basis of, the one-wire structural argument above.

### A trap: successful dock recycling without delivered information

A separate demonstration delivers **32 host-preactivated gamma–gamma reaction packets** sequentially to the *same* original auxiliary port. Each one triggers one native packet-local annihilation and leaves the contact port free again. The original receiver survives with **all original internal wires unchanged**. This is a physically reusable *contact site* in a superficial sense, but it conveys no retained state or distinguishable input history into the original seed. The same preactive pair can rewrite even when no docked contact is made; therefore counting its native rewrites as a successful communication gate would be a causal error.

## Verification summary

The complete inherited-and-new test suite ran in three groups with **933 tests passed / 0 failed** (330 early, 143 middle, 460 recent including 43 G-042 tests). The independent G-042 verifier replays **176 original native kernel rewrites**: 19 mixed-address trace, 121 forty-gamma trace, 32 repeated auxiliary pulses, and 4 principal-gate controls. The inherited source hash verification covers 406 G-041-manifest files and 120 founding-era Python modules. The inherited early SQLite tests emitted non-fatal resource warnings about unclosed connections; test outcomes were unaffected.

## Provenance and scientific boundary

- The original `genesis_kernel.py` and all inherited files are unchanged; only new G-042 research modules, result sets, tests, documentation and release metadata were added.
- Every external packet is host manufactured; every physical contact is a host operation.
- The open-loop FIFO is host-side state, obtained from public symbol history. The host computes and attaches to new agent IDs; it does not invent future gates or rewrite internal wires.
- Gate creation, packet-associated transformations, and release of native-born gates occur solely through the original six rewrite rules.
- Observations of event histories are recorded from actual `Universe.rewrite` calls, independently replayed with rule, pair and post-state hash checks.
- The fixed root stores the first input bit only, not an injective sequence code for all accepted messages. The FIFO itself is external bookkeeping, not native hereditary memory.
- The finite fuel and capacity counters still limit any execution. Neither an unbounded all-word decoder nor an indefinitely operating autonomous inhabitant follows.

## Conclusion — G-043 falsifiable hypothesis

G-042 establishes **compiled open-loop gate addressing** without graph traversal, and closes the simplistic proposal of an unchanged quiescent single-wire physical dock. Progress toward native self-renewal requires a substantially different interface contract. A defensible G-043 objective is to test a **preconstructed, nonquiescent native service loop or a multi-edge external port protocol**, with host intervention precisely specified and controls that distinguish packet-provided active computation from native internal selection.

**Acceptance:** an externally fixed logical address, both gamma/delta messages, repeated causal internal state changes, explicit physical contacts, no host-selected native gate IDs after initialization, and reproducible native-rule traces. A failed search must remain a bounded negative result, not a universal impossibility claim.
