# Genesis Seed 0.45 — G-045: Native Pointer Inheritance and Finite Binary Recording

## Abstract

**Positive constructive finding.** The original Genesis interaction-combinator kernel permits a stable root agent to keep one fixed auxiliary port while native rewrites move that port's connection from one message gate to its successor. A three-agent packet containing a *fixed gamma carrier*, a fixed gamma helper and a *variable gamma/delta payload* causes two gamma–gamma annihilations that advance the root pointer, followed by a payload-specific native rewrite that records one bit in a separate, predeclared delta receiver. This is done by exactly three native rewrites per input and does not require the experimenter to disconnect or rewire any root/receiver edge. A complete simulation of all **256 eight-symbol binary histories** yields **256 distinct terminal receiver vectors**, with all earlier bits preserved as later symbols are processed.

**Negative acceptance result.** The experimenter still constructs each packet, reads the root pointer to discover the physical gate, and attaches the carrier to that gate. All future gates, relay agents and bit registers are preconstructed before the first message. Thus the G-045 objective of an autonomous *fixed external attachment* is **not satisfied**. This is a finite, host-routed transducer, not a permanent physical input dock, self-replenishing circuit, independent inhabitant, life or intelligence.

## 1. Rules, provenance and admissible actions

The exact inherited `genesis_kernel.py` file has SHA-256 `67ae1afcbac32ca8d6422c95c331dfda5bba367cda8d6d4cfd2b85b9cec1ace2`. The only agent symbols are gamma (arity two), delta (arity two), and epsilon (arity zero). An interaction occurs only between principals connected to principals; it consumes both old agents and applies one of the six established rewrite rules. No kernel modification, new type, extra rewriting operation, network call, agent-inspection primitive inside the kernel, or time-driven spontaneous rewriting is introduced.

**Host-side actions** are initial circuit assembly, including all seeded future stages, manufacturing three fresh agents per input, selecting the next physical gate by looking at the root's adjacent endpoint, connecting the carrier to that gate's principal, and observing the final register vector. **Native actions** are the three `Universe.rewrite` operations after each contact. Neither register nor root is modified by host contact. These categories are kept separate in the machine-readable traces and independently replayed.

## 2. One-stage circuit and the physical pointer

For a stage `i`, the host has initially built a surviving delta root `R`, gamma gates `X_i` and `X_(i+1)`, gamma relay `Q_i`, gamma readout tap `T_i`, and delta register `S_i`. The following edges exist **before any input**:

```
(R,1)      -- (X_i,1)         [the moving pointer]
(X_i,2)    -- (Q_i,0)
(Q_i,2)    -- (X_(i+1),1)     [next prebuilt gate]
(Q_i,1)    -- (T_i,0)
(T_i,1)    -- (S_i,1)         [unwritten register]
```

The principal of `X_i` is initially free, and no principal–principal active pair exists anywhere in the constructed seed. The packet is the same geometry for both data symbols:

```
H : gamma carrier
P : gamma helper
B : gamma or delta payload

(H,1) -- (P,0)
(H,2) -- (P,1)
(P,2) -- (B,0)
```

Before contact this packet is dormant as well. The experimenter externally connects `(H,0)` to `(X_i,0)`, the **only host connection involving the seed for that stage**. The root's existing connection and the receiver register remain intact at this point.

The native sequence is then:

1. **Gamma–gamma annihilation (`X_i`, `H`).** Crossed auxiliary gluing moves `(R,1)` from `(X_i,1)` to `(P,1)`, and connects the principals of `Q_i` and `P`.
2. **Gamma–gamma annihilation (`Q_i`, `P`).** Crossed gluing now moves `(R,1)` from `(P,1)` to `(X_(i+1),1)`. The principal of the newly pointed-to `X_(i+1)` remains free. Simultaneously, the principal of `B` becomes connected to the principal of `T_i`.
3. **Payload-dependent rewrite (`T_i`, `B`).** When `B=gamma`, gamma–gamma annihilation frees `(S_i,1)`. When `B=delta`, gamma–delta commutation connects `(S_i,1)` to a *new delta principal*. The register owner `S_i` survives either outcome.

The native pointer transfer is input-independent because `H` and `P` are fixed gamma agents. The separate third rewrite stores the actual bit, so the two-symbol protocol does not fall into G-044's direct opposite-symbol principal lock at the root.

### One-stage truth table

| Input payload | Native rule sequence | Root endpoint afterwards | Register `(S_i,1)` afterwards | Next gate free? |
|---|---|---|---|---|
| gamma (G) | gamma–gamma, gamma–gamma, gamma–gamma | `(X_(i+1),1)` | free | Yes |
| delta (D) | gamma–gamma, gamma–gamma, gamma–delta | `(X_(i+1),1)` | delta principal | Yes |

The data signal changes a register through native rewrite. Packet manufacture and delivery remain host operations.

## 3. Finite chain, coding theorem and resource accounting

For an input budget of `n` messages, the host **preconstructs** one root, `n+1` gates, `n` relays, `n` taps and `n` registers, a total of **`4n+2` initial agents**. Each message then supplies a newly created three-agent packet, requiring **`3n` host-manufactured packet agents** over the run. Rewrites consume the previous stage's gate, relay, tap and relevant packet agents and leave the next gate available. The root and all receiver registers survive.

For any string `w` of length `n` in `{G,D}^n`, define a terminal observable `C_i(w)` at the predeclared `(S_i,1)` as `G` if free and `D` if joined to a delta principal. At step `i`, the first two native rewrites transfer the pointer and the third sets `C_i(w)=w_i`. The protocol never externally touches previously written receivers, and later native active pairs have no endpoint on a previously written G register. D registers are additionally principal-locked. Thus each earlier `C_j` for `j<i` remains unchanged. Induction on `i` gives

\[
(C_0(w),C_1(w),\ldots,C_{n-1}(w))=w.
\]

Consequently, the **vector** of preallocated receiver observations is injective over all `2^n` binary words. This does **not** mean a *single* fixed root port stores all `n` bits or that the substrate autonomously interprets them.

Let `d` be the number of delta payloads. The protocol executes `3n` native rewrites, and gamma–delta commutation creates four native agents for each D bit; there are therefore **`4d` native agent births**. The terminal number of surviving agents is **`n+2+4d`**, checked against the machine traces. Each G or D bit costs one host contact to a changing physical gate, and native computation has no independent way to connect the next packet to that gate. In particular, `n` must be chosen in advance and grows the initial seed linearly.

## 4. Measured results and controls

### Strong binary witness

| Quantity | Verified result |
|---|---:|
| All length-eight binary words | **256/256 completed** |
| Distinct eight-register native readout vectors | **256/256** |
| Native rewrites across all 256 length-eight experiments | 6,144 |
| Native-born agents across all 256 length-eight experiments | 4,096 |
| Alternating 64-message run | **64 accepted / 64 attempted** |
| Native rewrites in 64-message run | 192 |
| Initial agents in 64-message seed | 258 |
| Host-created packet agents in 64-message run | 192 |
| Native-born agents in alternating 64-message run | 128 |
| Agents surviving after alternating 64-message run | 194 |
| Renaming and rewrite scheduling checks | 32 + 12 passed |

A representative eight-message history, `GDGGDDGD`, is provided with every pre-contact state, every host-created agent and contact, every native active-pair rewrite and its post-state SHA-256, and the final rooted pointer and register state. Independently replayed versions include an agent-renamed witness and an alternate scheduler witness.

### Negative controls

- **No contact.** The same dormant packet is created but not attached; zero native rewrites occur and neither the root nor any receiver changes.
- **Disconnected contact.** The same packet contacts a disconnected gamma decoy gate. A native rewrite occurs, but neither the root nor any original receiver changes. Native activity by itself does not count as message delivery.
- **Payload flip.** With exactly the same packet shape and initial seeded circuit, changing *only* gamma to delta in the payload changes the receiver from free to delta-principal after native computation, while the root advances to the same next gate.
- **Kernel/hash audit.** The complete prior 0.44 release and all 120 original Python sources recorded in the 0.37 integrity file are checked unchanged. The verifier reconstructs all archived host operations and replays recorded native events through the original implementation.

## 5. Ancillary unary relay and a local obstruction

The separate `g045_pointer.py` study examines an even smaller two-agent packet directly touching a gate adjacent to the root pointer. For a **same-symbol** message, two native same-symbol annihilations advance the root pointer to the next prebuilt gate. Both a gamma-only and a mirrored delta-only 64-message finite relay succeed; each needs 128 native rewrites and produces zero native-born agents. With the **opposite symbol**, the *first* rewrite is gamma–delta commutation and transfers the root auxiliary onto the principal of a newly generated agent, creating a nonrewritable principal lock while the root survives.

This dichotomy is not an empirical coincidence. By the kernel rules, if `(R,i)` connects to a consumed arity-two agent's auxiliary port, then **gamma–delta** commutation reconnects that boundary directly to a newly generated **principal**, while gamma–epsilon or delta–epsilon erasure connects it to a new epsilon principal. A principal adjacent to surviving auxiliary `(R,i)` cannot itself enter a principal–principal active pair. In contrast, gamma–gamma or delta–delta annihilation can transfer the rooted edge through the other consumed agent's matching auxiliary to an **already-existing external auxiliary port**, provided that partner had been prewired. This is a local classification of a fixed root's edge, not a universal no-go theorem against arbitrary preprocessing or changing receivers.

The tests cover **48** local anchor/rule/landing combinations (36 ending in principal lock, eight in an auxiliary endpoint, four with root port freed). An independent complete enumeration of **104 two-agent packet designs** (26 labeled partial matchings of five packet ports × two fixed helper symbols × two anchored gate symbols) finds **zero** cases in which *both* direct gamma and delta contacts preserve a ready auxiliary pointer. Each of those 104 designs locks the root on its opposite-symbol branch. This result is restricted to that input interface, not all Genesis circuits; the constant-carrier three-agent construction above demonstrates why a direct-contact-only negative result must not be extrapolated to preprocessed inputs.

Across all `256` eight-message words for each direct-gate unary seed, only the all-matching word completes all eight handoffs. The other 255 terminate at the first opposite-symbol lock. This is a negative control that motivates the successful constant-carrier design.

## 6. Precise conclusion and G-046 hypothesis

G-045 demonstrates **a natively changing rooted pointer, binary-independent pointer handoff, and finite native write-once memory** in an interaction-combinator port graph without changing the original six laws. It does **not** demonstrate a persistent externally addressable communication service because the experimenter still dereferences the root edge and physically contacts the pointed-to gate. It does **not** demonstrate spontaneous messaging, native packet construction, autonomous growth, indefinite binary memory, a circuit that accepts an arbitrary number of inputs, life or intelligence.

**G-046 falsifiable hypothesis:** Can a newly designed fixed port or a self-renewing internal router *consume a packet presented at the same initial physical boundary each time*, use the root pointer natively to activate the correct internal successor without host graph traversal, and still write a distinguishing bit through native computation? Require independent controls with the same boundary and packet protocol for G, D and no input. Any host-side gate traversal, changing-contact target, injection of hidden active pairs, or per-stage register rewiring must be explicitly excluded from success. Initially preallocated finite storage is permitted for a first fixed-dock proof, but must be distinguished from a later unbounded-resource claim.
