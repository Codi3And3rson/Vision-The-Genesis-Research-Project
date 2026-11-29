# Genesis Seed 0.37 — G-037 Selected-Successor to Decoder Coupling

**Status:** Reproducible constructive result for **terminal two-symbol discrimination**, with an unresolved requirement for a reusable output and a renewed third input. The original six native graph rewrite laws are unchanged.

## Research question

Can the gate selected by the first `gamma`/`delta` input perform a second native computation that changes a surviving receiver's output differently for `gamma` and `delta`, without resetting the world or selecting a gate by the second input's symbol?

**Yes, in a finite engineered terminal circuit.** Both possible first symbols leave exactly one candidate gate exposed. A common, preselected three-agent second-packet geometry is attached at that exposed gate by the laboratory. Native rewrites then give four distinct receiver-port observations over all four binary input words. **No**, this is not a reusable interface: two terminal observations end in principal-port locks, and no third successor becomes available.

## Founding mathematical laws

The inherited `genesis_kernel.py` has SHA-256 `67ae1afcbac32ca8d6422c95c331dfda5bba367cda8d6d4cfd2b85b9cec1ace2`. All native state transitions continue to be executed solely through `Universe.rewrite`. Gamma–gamma, delta–delta annihilation; gamma–delta commutation; gamma/epsilon, delta/epsilon erasure; and epsilon–epsilon remain the only six native rules. The kernel is not modified.

## Preconstructed circuit and external input protocol

Begin with the dormant G-036 selector graph, itself a G-033 mutable decoder plus the preinstalled selector and alternate gate. Before any input, attach exactly two **host-constructed ordinary wires**:

1. `primary.gamma.aux1` (initial node 16) to original agent 14's aux2.
2. `alternate.delta.aux2` (initial node 18) to selector agent 17's aux2.

These ports are initially free; the additions create no active principal–principal pair. Both successor principals remain protected until after the first host-created contact and native reactions. All four input words reuse exactly the same preconstructed graph.

The first input is supplied through the G-036 host protocol (set a prebuilt payload symbol, then externally connect the prebuilt packet carrier principal to the initial head principal). Native transformations expose one of two successor principal ports. For the second symbol, the experimenter constructs three agents: (1) the requested input agent, (2) fixed gamma helper, (3) fixed delta neutral. The eight indexed ports are `(input.aux1, input.aux2, helper.principal, helper.aux1, helper.aux2, neutral.principal, neutral.aux1, neutral.aux2)`. Their fixed internal connections are `(1,5), (3,6), (4,7)`. The input principal is then **externally contacted** to the sole available gate principal among the two predeclared gate candidates. Geometry does not vary with the first input or second input, except for the second input agent's symbol.

The two gate candidates are treated as sharing an **idealized dock** inherited from G-036. The host checks which gate principal is free; this is still an externally implemented contact procedure, not a fixed physical socket or native encounter law. There is no reset between contacts. The second packet has no active principal–principal pair before contact, and merely contacting it does not directly change the receiver readout.

## Four-word terminal truth table

The receiver is the same surviving delta agent (initial node 1), and its fixed observation point is auxiliary port 2. `Peer port` is the port of the agent attached to that observation point, not a numerical node identity.

| Word | First response | Final receiver response | First rewrites | Second rewrites | Receiver survives | Output remains mutable | Next gate available |
|---|---|---|---:|---:|---|---|---|
| GG | delta aux2 | **gamma aux2** | 5 | 2 | Yes | **Yes** | No |
| GD | delta aux2 | **delta principal 0** | 5 | 3 | Yes | **No** | No |
| DG | delta aux1 | **gamma principal 0** | 6 | 3 | Yes | **No** | No |
| DD | delta aux1 | **gamma aux1** | 6 | 2 | Yes | **Yes** | No |

All four second inputs change the observed receiver connection; the four terminal observations are pairwise distinct, so both symbols are distinguishable within each first-input branch. The middle two mixed-word outcomes attach the surviving receiver to an agent's principal port and thereby enter an absorbing state under the scoped original-law invariant. Even for GG/DD, the circuit does not expose a third gate: a mutable receiver readout does not imply a renewable input.

## Causal ablation controls

The exact same fixed packet is applied to four initial constructions; all four words are run separately from each construction's initial state:

| Preconstructed relays | Words with second receiver change | All four terminal outputs unique? |
|---|---:|---|
| Neither | 0/4 | No |
| Primary only | 2/4 | No |
| Alternate only | 0/4 | No |
| Both | **4/4** | **Yes** |

This shows the additional relay topology is causally required for the selected four-way readout, under the tested ablations. It does **not** prove the passive receiver observation wire controls the computation, nor establish that the circuit can be used indefinitely.

## Bounded three-agent packet survey

The search exhaustively enumerates all partial non-overlapping pairings of the eight available packet ports, excludes shapes with a pre-contact active principal pair, and combines them with all nine helper/neutral symbol assignments from `gamma`, `delta`, and `epsilon`. A single geometry is always tested against all four two-input words, without tuning to the first input. Reported counts are **packet designs**, not unrelated graph-isomorphism classes.

- Designs evaluated: **6,192**.
- Designs with all four valid, quiescent continuations: **3,016**.
- Designs distinguishing the second bit after either first bit: **2,512**.
- Designs yielding four unique final receiver observations: **2,043**.
- Designs with a second change in all four words: **592**.
- Designs with all four changes and second-bit distinction: **212**.
- Designs achieving all four second changes, distinction and mutable receiver: **0** in the searched packet family.

The selected three-agent packet is one bounded experimental witness; the search is **not** exhaustive over larger circuits, all graph embeddings, or arbitrary packet topologies.

## Invariance and replay evidence

`g037_coupling.py` contains 50 paired scheduling and node-ID conditions (min, max, 16 seeded randomized schedulers, 32 seeded relabelings), covering **200** complete two-word histories. In all 50 conditions, the four final outcomes remain distinct and all four second inputs change the receiver. A finite invariance check does not prove independence from all fair asynchronous schedulers.

`g037_results.json` archives full before-contact, after-contact, and final states plus every native rewrite of all four witness histories. `g037_coupling.py verify` re-creates both external packet contacts and replays all rewrites with full intermediate SHA-256 state hash comparison. The `--full` option independently reconstructs the 6,192-design numerical survey, robustness conditions and causal ablations, and compares to the archive.

## What is not established

- No true fixed physical inlet: the laboratory externally attaches packets to whichever of two predeclared, idealized co-located gates is free.
- No self-organized discovery: the selector, two relay wires, and all input packets are externally prepared.
- No autonomous third message: **0/4** histories exposes a successor gate after the second input.
- No fully reusable decoder: **2/4** second-message outcomes lock the receiver's observed port.
- No mathematical life, intelligence, inheritance, repair or sustained autonomous computation is implied.

## Next falsifiable objective — G-038

**Terminal-state normalization with branch information preservation.** Search for a *native* post-second-message network which transforms the locked GD and DG outputs into distinct mutable auxiliary observations and exposes a third gate, while leaving GG and DD valid. All four words must be tested from an identical initial circuit, with externally prepared but identical-format packets and no resets. The experiment must not silently use a host-provided state decoder or post hoc graph changes.
