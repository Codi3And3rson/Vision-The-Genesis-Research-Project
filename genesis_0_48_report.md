# Genesis Seed 0.48 — G-048: Endogenous Carrier Production and Causal Delivery

**Experiment date:** 2026-11-23  
**Scope:** the original six `Universe.rewrite` interaction-combinator rules; finite initial networks; standard-library Python; **no host mutation of the Universe after initialization**.  
**Scientific status:** positive for native-born carriers, receiver-side causal reaction, and finite triggered relaying; negative/unproven for autonomous generation of novel information, unbounded communications, reproduction, intelligence, and self-sustaining life.

## Abstract

G-047 demonstrated a constant *client-facing* service name but required an external adapter to construct every message packet and select the current native input gate. G-048 removes that runtime host participation. The experimenter constructs one complete finite initial net and only applies the kernel's original local rewrite rules thereafter. A gamma–delta source interaction produces genuinely **new** gamma/delta carriers; a newly created carrier reaches the principal port of a distinct receiver and induces a further native interaction. That reaction changes the readout of a surviving register, even though no packet was built or externally connected after initialization.

Two complementary demonstrations were verified:

1. **Closed-net two-symbol transmission:** the experimenter pre-encodes a finite `G/D` word in the initial connections from source to receivers. Each source pair produces its selected carrier by native commutation, and each receiver rewrites natively, retaining one distinct terminal bit. All **256** possible eight-symbol seeds decode correctly, requiring **16 native rewrites** each and **zero** runtime host contacts.
2. **Triggered serial propagation:** a single initially active gamma–delta source drives up to **64 initially dormant** relays and receivers. Initial `D` induces **128 successive native rewrites**, reaches all 64 recipients, and leaves 64 `D` terminal observations. An otherwise comparable `G` source performs only two rewrites and leaves 63 downstream receivers untouched. No downstream gate selection, packet manufacture or wire editing is performed by the host.

The first demonstration encodes the entire word before execution; its eight source pairs are all active initially and the modules can compute independently. The second demonstration has only **one initial active pair** and a causal sequence of native-created carriers, but the repeated `D` signal and its entire relay route are predetermined by the finite initial architecture. Neither creates an arbitrary new message after initialization. Both runs eventually terminate.

## 1. Kernel, boundary and causal definitions

`Universe` contains only gamma (arity 2), delta (arity 2), epsilon (arity 0), wires and finite host-side fuel/capacity. A native rewrite is enabled solely by two principal ports linked to each other. The unchanged gamma–delta rule consumes two agents and creates **two gamma agents and two delta agents**, with new principal ports at the old boundary endpoints.

The experimental division of responsibilities is explicit:

| Operation | Before initialization finishes | During G-048 execution |
|---|---|---|
| Choose binary data/initial circuit geometry | **Host** | Not permitted |
| Allocate initial senders, receivers and readouts | **Host** | Not permitted |
| Connect initial source, register and relay edges | **Host** | Not permitted |
| Allocate or connect an input packet | Not needed | **None** |
| Resolve a changing physical gate address | Not needed | **None** |
| Form native-born gamma/delta carrier | Not available before first rewrite | **Native** |
| Deliver carrier to distinct receiver | Prewired auxiliary-to-principal edge | **Native rule creates principal–principal active pair** |
| Alter receiver-linked register observation | Not yet written | **Native** |
| Decide which active pair to execute | Host kernel scheduler | Host kernel scheduler; **not** a communication input |
| Allocate more computation fuel or circuit capacity | Finite initial configuration | **None** |

The host's choice of initial configuration is not itself spontaneous information generation. The simulation loop detects and executes active native pairs but never calls `connect` or `new_agent` after the seed has been built; those two kernel methods can be invoked **internally** by `rewrite` for native rule execution.

## 2. Binary birth-and-delivery construction

A single bit starts with four agents: a gamma sender `Sγ`, delta sender `Sδ`, gamma receiver `R` and surviving delta register `M`. The sender principals are wired to form the **only initial active pair** in that module. `(M,1)` is wired to `(R,1)`, giving both initial configurations the **same** anchored readout, `linked(gamma, auxiliary 1)`.

The bit is chosen *once*, at initial construction:

- `G`: wire receiver principal `(R,0)` to sender **delta** auxiliary `(Sδ,1)`.
- `D`: wire receiver principal `(R,0)` to sender **gamma** auxiliary `(Sγ,1)`.

The original gamma–delta commutation makes a **new gamma principal at the old sender-delta auxiliary** and a **new delta principal at the old sender-gamma auxiliary**. Consequently, the selected carrier is native-born **gamma for G**, or native-born **delta for D**. That carrier is attached to the receiver principal, creating a new active pair with `R` that did **not** exist at time zero.

The second native interaction performs the recording:

| Pre-encoded symbol | Native sender rule | Native receiver rule | `(M,1)` final observation | Code |
|---|---|---|---|---|
| G | gamma–delta | gamma–gamma | `linked(delta, auxiliary 1)` | G |
| D | gamma–delta | gamma–delta | `linked(delta, principal 0)` | D |

Both initial `(M,1)` observations are identical. No terminal bit is counted until its receiver interaction has executed. The D state contains a principal lock; the G state uses an auxiliary connection. The recipient agent itself is consumed; the register agent survives. The detector reads only `M`'s auxiliary 1, not an external host ledger of the selected bit.

For an `n`-bit word, G-048 uses `n` separately prepared modules. Because these modules are independent, their native rewrites can be interleaved by the scheduler without changing the final register vector. This is **parallel, preprogrammed execution**, not a single sequential communication protocol.

## 3. Optional conditional downstream forwarding

A separate gamma receiver `P` and surviving delta register `N` can be added per module. The initial wire `(R,2)`–`(P,0)` connects the first receiver to the downstream circuit. The first native source reaction and receiver reaction still produce the same primary code.

- **D case:** receiver gamma–delta commutation creates a *new delta principal* at the boundary linked to `(P,0)`. The resulting **third** gamma–delta interaction consumes downstream `P` and changes `(N,1)` to `linked(delta, principal 0)`.
- **G case:** receiver gamma–gamma annihilation does **not** create an active principal pair at `P`, so `(N,1)` remains `linked(gamma, auxiliary 1)` and no third rewrite occurs.

Thus D causes a second-generation native interaction in the downstream circuit, while G causes none. This is *conditional forwarding*, **not** a complete two-symbol second-hop protocol: the G branch is represented by the absence of activity at the second receiver.

## 4. Serial endogenous relay: one initial active pair

To avoid confusing many simultaneously preactivated modules with a causal message sequence, G-048 also constructs one serial relay. An initial source sender pair is active. All downstream relay gamma principals are wired to the **auxiliary** ports of earlier gamma receivers and are initially **dormant**. Each relay's gamma auxiliary 1 is prewired to the next gamma receiver principal. Every receiver has its own anchored delta register.

When the first source encodes D:

1. Initial sender gamma–delta commutes; a new delta carrier becomes principal-active with receiver `R₀`.
2. `R₀` gamma–delta commutes; a new delta carrier becomes principal-active with dormant gamma relay `L₁`.
3. `L₁` gamma–delta commutes; a **new** delta carrier becomes active with `R₁`.
4. The same alternating relay/receiver pattern repeats, ending at the last preconstructed register.

Every step is an actual application of the native gamma–delta rule. Only **one** principal pair is active at a time. The next pair is created by the immediately preceding native rewrite; no host chooses or connects the new recipient after initialization.

When the first source encodes G, receiver `R₀` instead undergoes gamma–gamma annihilation and the downstream relay is not activated. This branch-sensitive failure to propagate provides the causal contrast. For depth `n`:

| Property | First input G | First input D |
|---|---:|---:|
| Initial active pairs | 1 | 1 |
| Initial seed agents | `3n+1` | `3n+1` |
| Native rewrites | 2 | `2n` |
| Native-created agent IDs | 4 | `8n` |
| Final agent count | `3n+1` | `7n+1` |
| Last `n−1` receiver observations | Unwritten | All D |
| Host contacts after initialization | 0 | 0 |

At `n=64`, the seed has **193 agents**. D triggers **128** native interactions, **512** native agent ID creations, and **64** D observations, ending with **449 agents**. G triggers only two rewrites and stops after writing the first G. The causal path and all receiver capacity are preconstructed, so this is **finite seeded replication of a bit**, not independent creation of 64 new arbitrary messages.

## 5. Exhaustive and stress tests

| Measure | Result |
|---|---:|
| Exhaustive pre-encoded eight-bit histories | 256/256 correctly read |
| Distinct primary eight-bit readout vectors | 256 |
| Unrelayed total native rewrites across those 256 worlds | 4,096 |
| Unrelayed rewrites per eight-bit world | 16 |
| With conditional downstream circuit: histories correct | 256/256 |
| With downstream circuit: total rewrites across all worlds | 5,120 |
| With downstream circuit: rewrite range per world | 16–24 |
| Closed-net 64-bit alternating world: rewrites | 160 with downstream forwarding |
| Serial chain with a single active pair: depth | 64 |
| Serial D depth 64: native interactions | 128 |
| Serial G depth 64: native interactions | 2 |
| Runtime `Universe.connect` calls by host | **0** |
| Runtime packet allocations by host | **0** |
| Native rewrite law modifications | **0** |

Replay witnesses save complete `Universe.state()` snapshots at the initial and terminal boundaries, every native pair, created agent ID range, rule, and resulting SHA-256 state hash. Independent replay reconstructs the seed and invokes only native `Universe.rewrite` on the recorded active pair; it validates that the receiver's partner ID was actually created during an earlier sender/relay native rewrite.

## 6. Causal counterfactuals

**Missing source activation.** Leave the sender principal ports unconnected at construction. No active pair exists and no register is written. For the serial circuit this suppresses **all** downstream delivery.

**Disconnected receiver.** The sender can still undergo a native gamma–delta commutation and create four new agents. But if its auxiliary boundary was not connected to the receiver principal at time zero, the receiver register remains unchanged. **Native activity alone is insufficient.**

**Insufficient fuel.** Give the circuit exactly one native rewrite. The sender manufactures a carrier, but the receiver cannot execute its follow-up rewrite; the recorded bit remains unknown. Finite host fuel bounds the number of rewrites by definition.

**Counterfactual first bit.** With the same number of agents, initial readout, and relay structure, changing only the source-side connection from D to G stops serial propagation. This directly tests the effect of information encoded at construction rather than scheduler side effects.

**Agent relabeling and scheduling.** Selected multi-bit examples were rechecked with 72 agent-label permutations and 24 scheduling variants. The readout vectors and native rewrite counts are unchanged within the tested family. This does not establish confluence for all arbitrary Genesis networks.

**Tamper rejection.** Changing a saved event hash or replacing a native active pair in the archive causes the independent replay to fail. No supplemental host messages are inserted during replay.

## 7. Release verification and regression status

The final G-048 release was checked by five disjoint inherited-plus-new regression groups, totaling **1,252/1,252 tests passed**, including **77 direct G-048 tests**. The independent full verifier recomputed both 256-history surveys, the serial controls and long-run results; it independently replayed **253 native rewrites** (105 parallel and 148 serial) and checked the original 120 founding Python source-file hashes plus the 476 inherited G-047 release files. Its ordinary mode also checks the full G-048 release manifest.

The regression command output is preserved in `G048_REGRESSION_*.log`; the exact modules and counts are in `g048_regression_groups.json`. Older inherited tests may emit non-fatal SQLite file-closure warnings. These are logged rather than treated as absent.

## 8. Formal limitation: fuel and preprogrammed information

For a fixed finite seed with initial computation fuel `F`, each native rewrite consumes exactly one unit of fuel; without post-initial host replenishment,

\[N_{\text{native rewrites}} \leq F.\]

Therefore no run under this *specific finite-fuel experiment protocol* can demonstrate an infinite sequence of native rewrites. Furthermore, in the eight-bit circuit all eight values are encoded in eight separate pieces of initial wiring. In the serial circuit only the initial G/D choice is variable and all later active D carriers repeat the same pre-specified signal through prepared hardware. The experiments do not show novel information selection, open-ended learning, native discovery of new recipients, nonterminating communication, self-organization, self-repair, or independent life.

A host scheduler still chooses and applies native rewrites, as it does in every prior Genesis experiment; this is **not** a post-initial message contact, but neither should an external scheduling policy be mistaken for an internal agent's intention.

## 9. Next falsifiable objective — G-049

**Can a closed Genesis world produce a second, independently variable internal message because of native computation on a first message, rather than because both values and their destinations were prewired before execution?**

The next acceptance test should require a **single causally connected sender–receiver system**, at least two serial message-generation stages, and **both gamma and delta outcomes** at the later stage under a fixed initial protocol. The later choice must come from a native computational state and not from a host-selected port, readout convention, schedule, or a separate preactivated message module. The verifier must preserve event provenance and resource accounting and include counterfactual worlds differing in one internal initial state.

Only a positive result on those conditions would support a stronger form of endogenous communication than G-048's finite seeded binary transmission and conditional repeated-D relay.
