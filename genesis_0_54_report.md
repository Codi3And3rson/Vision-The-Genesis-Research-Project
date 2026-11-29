# Genesis Scientific Report — Objective G-054

**Date:** 23 November 2026  
**Research objective:** Determine whether the unchanged interaction-combinator kernel can produce a *physical*, sender-detached binary message: a native-born gamma or delta with both auxiliary ports free and a single standardized principal-port connection.

## Executive conclusion

**Native physical cleanup is possible for either carrier kind separately. Full two-value physical message normalization remains unproven.** In two seven-agent, initially closed circuits, one initial native active pair triggers a gamma–delta commutation followed by two native same-kind annihilations. Each circuit terminates with a newly born output agent (respectively gamma or delta) attached by principal port 0 to an unchanged observer auxiliary port 1, and with **both output auxiliaries free**. The two designs have **different initial wiring**: they do not implement a common binary transducer.

A second seven-agent construction has **identical initial wiring across its two input worlds**; only the symbol of agent 2 changes. Both results are native-born output principals, correctly gamma for gamma and delta for delta, at the same observer port. Its gamma output has both auxiliary ports free. Its delta output retains two auxiliary connections to the principals of surviving agents. These wires are structurally locked in the specified dock arrangement.

A deterministic, restricted survey of **7,424** seven-agent variants finds **616** with correct native-born principal outputs for both input values, **36** that additionally clean the gamma output, and **zero** that clean both outputs. This is a **bounded negative result**, not a theorem about arbitrary interaction nets or larger circuits.

Neither the separate examples nor the joint binary example establishes an isolated NAND module, native XOR, automatically delivered communications between independent modules, self-reproduction, open-ended computing, or unbounded information creation.

## Substrate, protocol and accounting

The unchanged `genesis_kernel.Universe` implements exactly the original three agent kinds (`gamma`, `delta`, `epsilon`) and six interaction laws. The founding kernel hash is

`67ae1afcbac32ca8d6422c95c331dfda5bba367cda8d6d4cfd2b85b9cec1ace2`.

After initializing an experiment, the host performs **only enabled `Universe.rewrite` calls**. There is no runtime allocation, wiring, packet insertion, disconnection, gate selection or pointer redirection by the host. The host still determines the initial graph, supplies a rewrite schedule, and reads the terminal state. Sampled schedule and agent-renaming tests are not a universal proof of confluence.

Define a *clean terminal carrier* attached to a fixed observation dock `(d,1)` as a live agent `c` such that:

1. `(d,1)` is connected to `(c,0)`;
2. `c` was **born during a native rewrite**, not allocated at initialization;
3. `(c,1)` and `(c,2)` are both **unconnected** at the terminal observation;
4. `d` survives and the net has no active pairs.

The dock's own agent is an observer, not a receiver performing a principal–principal interaction. This experiment proves **availability and isolation of an output**; it does not prove autonomous subsequent delivery.

## Witness I — distinct symbol-specific cleaning circuits

Each witness starts with the same seven agent **kinds** in ID order:

`gamma, delta, delta, delta, gamma, gamma, gamma`.

Agents 1 and 2 form the only initial principal–principal active pair. Agent 7 is the surviving observer and `(7,1)` is the externally fixed observation port.

The **gamma-output** wiring is:

```text
(1,0)--(2,0)    initial gamma–delta active pair
(1,1)--(3,0)    native delta cleanup A
(1,2)--(4,0)    native delta cleanup B
(2,1)--(7,1)    stable observer dock
```

The **delta-output** wiring is:

```text
(1,0)--(2,0)    initial gamma–delta active pair
(2,1)--(5,0)    native gamma cleanup A
(2,2)--(6,0)    native gamma cleanup B
(1,1)--(7,1)    stable observer dock
```

The initial gamma–delta commutation creates four agents: two new deltas and two new gammas. Two secondary delta–delta annihilations, in the gamma-output circuit, free both auxiliary ports of the new gamma connected to the dock. The delta-output circuit instead uses two gamma–gamma annihilations to free both auxiliary ports of the new delta. These are native causal cleanup reactions, not host wire removals.

| Template | Output | Agents initialized | Wires initialized | Native rewrites | Output born natively | Output auxiliary ports |
|---|---|---:|---:|---:|---|---|
| Gamma-specific | gamma | 7 | 4 | 3 | yes | both free |
| Delta-specific | delta | 7 | 4 | 3 | yes | both free |

The native output has a uniform *terminal form* in the two examples, but choosing the example requires choosing a different initialization. These are **two constructions**, not one binary input-driven standardizer.

## Witness II — one geometry, two correct native-born outputs

A second net contains exactly seven initial agents. IDs 1–7 are:

`gamma, INPUT, gamma, delta, gamma, delta, delta`, where `INPUT` is gamma or delta and **the sole difference between the two worlds**.

Its seven initial wires, identically present in both worlds, are:

```text
(1,0)--(2,0)    initial active pair
(3,1)--(1,1)    fixed observer dock
(2,2)--(4,1)
(1,2)--(5,0)
(2,1)--(4,0)
(5,1)--(6,0)
(5,2)--(7,0)
```

All native rewrites are completed to quiescence. The terminal `(3,1)` readout is:

| Input symbol | Output symbol | Native-born principal | Aux-1 | Aux-2 | Rewrites | Fully clean? |
|---|---|---|---|---|---:|---|
| gamma | gamma | yes | free | free | 4 | **yes** |
| delta | delta | yes | delta principal `(12,0)` | gamma principal `(22,0)` | 7 | **no** |

This is a **type-preserving, fixed-output-port binary transformation** with an asymmetric isolation outcome. Both outputs satisfy native provenance and the common physical principal-output address. The delta output fails the free-auxiliary condition.

### A port-locking lemma for the strict dock

Let `d` and `c` be live agents with the permanent direct wire `d.aux1 -- c.principal`. Suppose a wire from `c.auxi` goes to `x.principal`. As long as `d` and `c` remain present and that direct dock connection persists, neither `c` nor `x` can be consumed by an interaction:

- `c.principal` is connected to an **auxiliary**, not another principal, so `c` is not in a native active pair.
- `x.principal` is also connected to an **auxiliary**, not another principal, so `x` is not in a native active pair.
- The kernel changes wires only at ports belonging to agents **consumed** in the rewrite. Neither endpoint of the wire `c.auxi -- x.principal` can be consumed under those conditions.

Thus the direct wire is invariant through any native rewrite sequence that preserves the dock. This is a **local structural obstruction**, not a global impossibility theorem for all circuits. A valid complete binary normalizer must prevent such locked links from forming, or use a different, potentially late-binding output protocol.

In the delta input branch of Witness II, two such wires remain: `(8,1)--(12,0)` and `(8,2)--(22,0)` while `(3,1)--(8,0)` preserves the dock. The gamma branch avoids this obstacle through two earlier same-kind annihilations that free both auxiliary ports.

## Intervention and causal controls

The release archives **12 explicitly pre-initialization wire-deletion controls**, distinct from post-initialization host modifications. They start from a different initial net and therefore do not contribute to the proof of native-only execution in an original witness:

- Deleting the initial active-pair wire stops every native rewrite in all four principal witness settings.
- Deleting either symbol-specific cleaner wire prevents a fully free-auxiliary output; a second-stage annihilation is causally necessary.
- Deleting the observer's initial dock connection yields no terminal dock peer in the isolated-cleaner templates and the shared-wiring template.

Four baseline worlds and twelve controls produce **42 native rewrites** in total. The independent verifier reconstructs each initial graph and replays each native event with rule, active-pair ancestry, birth IDs and before/after state hashes. A separate locality test attaches and rewrites an independent pair after reaching the locked delta output, confirming the output's two locked wires remain unchanged. This auxiliary test is an explicit host-created thought experiment, not part of the native baseline.

## Restricted seven-agent topology survey

The local screen enumerates two seven-wire scaffolds (the one used in Witness II and a second related arrangement), all 16 binary assignments of helper agent kinds 4–7, and every partial matching of seven initially unoccupied ports within each scaffold (**232** possible partial matchings):

`2 scaffolds × 16 helper choices × 232 matchings = 7,424 designs`.

The input at agent 2 is varied between gamma and delta **without changing any wire**. Only candidates with exactly the initial principal–principal pair `(1,2)` and terminal normalization within the fixed `fuel=65`, `capacity=110` bounds are counted as valid two-world designs. This is a small, highly restricted family, not a complete search over all possible interaction nets.

| Measure | Count |
|---|---:|
| Nominal seven-agent designs | 7,424 |
| Designs with resource-safe evaluation of both inputs | 4,554 |
| Designs with valid, quiescent two-world results | 3,430 |
| Correct native-born principal outputs for both inputs | **616** |
| Among those: at least gamma output clean | 36 |
| Among those: delta output clean | **0** |
| Both gamma and delta clean in the same wiring | **0** |

The screen is reproducible from `g054_screen.py` and its complete aggregate data is in `g054_screen.json`. A zero means *not found in this family*, not *mathematically forbidden*.

## Robustness and provenance

There are **384** additional finite schedule and agent-ID-relabeling checks:

`2 circuit families × 2 output cases × 3 scheduler strategies × 32 relabeling seeds`.

All 384 preserve the relevant output kind, native birth property, principal-output role, terminal cleanliness classification and native rewrite count. This sampled result does not prove that every possible scheduler produces the same terminal graph for arbitrary kernels or seeds.

The independently replayable event traces contain **42 native rewrites** from 16 initialized worlds. Both witnesses have no runtime host-side graph mutations; all input information is supplied by selecting the initial agent kind or initial topology. No independent new entropy, spontaneous goals, resource-independent continuation or universal machine is claimed.

## Conclusion and next falsifiable objective

G-054 establishes the **existence of native physical auxiliary detachment** and an instructive **partial fixed-geometry binary interface**. The obstruction is not that native rewrites cannot free ports—they can. The problem is arranging the binary-dependent cleanup *before a carrier becomes latched to a stable observer*, avoiding permanent auxiliary-to-principal locks.

**G-055 should seek a late-binding, self-cleaning binary output circuit**: the same predeclared topology, only a gamma/delta initial-input distinction, native-born output principal for both values, both auxiliary ports free, no host graph mutations, and demonstrated delivery to an independent dormant receiver after native preparation. Any counterexample must be checked against all two-input worlds, causal cut controls and scheduling differences.
