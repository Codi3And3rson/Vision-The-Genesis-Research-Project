# Genesis 0.51 — Compositional endogenous logic

**Objective G-051:** Determine whether an output carrier born in one native
Boolean circuit can participate in later computation, with no host-created
packet, new connection or gate selection after initialization. Where possible,
realize `NAND(NAND(A,B), C)` and examine whether the evidence supports freely
composable NAND modules or native XOR.

## 1. Main result and mathematical meaning

Two **distinct** finite, closed-net witnesses were constructed and executed
against the original six interaction rules in `genesis_kernel.py`:

1. **12-agent composed-readout witness.** Eight independent counterfactual
   worlds (all combinations A, B, C ∈ {gamma,delta}) have the same 13 physical
   connections and initially one active principal pair. They compute
   `Y = NOT(NAND(A,B) AND C)` using an identical initial observation at the
   original output register 12. The first NAND carrier is born inside the net
   and interacts with original receiver 3. The third-input agent 9 subsequently
   interacts, in every world, with a **native-born** partner. No runtime host
   mutation occurs. The original output register survives.
2. **8-agent direct-contact witness.** The G-050 first-stage output carrier
   meets original receiver 3 whose symbol itself represents independent input
   C. This is a **direct principal-principal interaction involving the
   native-born NAND carrier** for all eight combinations. All eight final
   register peers are native-born. However, the downstream truth table differs
   from `NAND(NAND(A,B), C)`, so this does **not** constitute an isolated
   second NAND gate. Its register's *initial* observation also exposes C and
   must not be treated as constant across the worlds.

The achievements are related, but they do **not** jointly establish two
portable, isolated G-050 NAND components. This limitation is part of the
positive scientific result, not an omitted test.

## 2. Twelve-agent construction

Start with G-050's eight-agent, nine-wire NAND hardware. Preserve eight of its
edges, omitting the original `(3,1)–(4,1)` readout link, and add four agents:

| Agent | Initially | Role |
|---|---|---|
| 9 | gamma or delta | Third independent input C |
| 10 | gamma | Fixed auxiliary helper |
| 11 | delta | Conditional output hub |
| 12 | delta | Surviving, independent terminal register |

Five new wires connect `(3,1)–(9,0)`, `(3,2)–(10,0)`,
`(9,1)–(4,1)`, `(9,2)–(11,0)` and `(11,1)–(12,1)`. Thus the
original hardware has **12 agents and 13 wires**, the only initial active
pair `(1,2)`, and the original output register 12 always initially reads
`linked(delta, auxiliary 1)`. Only the symbols of agents 2 (A), 6 (B) and 9
(C) vary between worlds. Capacity is 260, fuel is 200.

When the source `(1,2)` rewrites, the unchanged G-050 subgraph manufactures
the appropriate NAND(A,B) carrier. It reaches receiver 3 at the same principal
port in all four A/B cases. Independent input 9 is subsequently consumed in a
native interaction with a partner born after initialization. The hub 11 and
output register 12 encode the three-input result, sometimes by **retaining
the original default delta output** rather than emitting a replacement.

## 3. Entire three-input truth table

gamma=1, delta=0. `NAND(NAND(A,B),C)` is gamma except when `NAND(A,B)=1`
and `C=1`.

| A | B | C | NAND(A,B) | Terminal Y | Rewrites | New agents born | Peak live | Output terminal peer native-born? |
|---|---|---|---|---|---:|---:|---:|---|
| G | G | G | D | G | 11 | 20 | 16 | yes |
| G | G | D | D | G | 10 | 20 | 14 | yes |
| G | D | G | G | D | 6 | 8 | 12 | **no — default** |
| G | D | D | G | G | 7 | 16 | 14 | yes |
| D | G | G | G | D | 19 | 48 | 24 | **no — default** |
| D | G | D | G | G | 26 | 72 | 32 | yes |
| D | D | G | G | D | 11 | 24 | 20 | **no — default** |
| D | D | D | G | G | 14 | 36 | 22 | yes |

The constructed truth table correctly factors through the *logical value* of
`NAND(A,B)` for every input combination. It is a finite functional result,
not a general modular isolation theorem. The 12-agent worlds consume
**104 native rewrites** combined, including all eight separate configurations.

**Default-zero accounting.** For GDG, DGG and DDG, the third input still
reacts with a native-born partner, but the original output hub 11 and register
12 retain their initial delta connection, with no born output peer. That is a
legitimate static Boolean-zero observation, but **not a new delta output
carrier**. The other five branches end linked to born gamma peers. Any
requirement for a native-born output in *every* Boolean branch remains open.

## 4. Direct native-carrier-to-second-input test

A separate, simpler experiment uses the **same original eight G-050 agents
and nine wires**, but varies original receiver 3 itself to gamma or delta to
encode C. The original 1–2 source computes NAND(A,B) regardless of C until
the first carrier arrives. That carrier is native-born, and participates
directly in an active principal-principal pair with C's original agent 3
in **all eight** test worlds. The original register 4 survives and always ends
linked to a native-born peer.

Its observed terminal symbols, in order GGG, GGD, GDG, GDD, DGG, DGD, DDG,
DDD, are **D, D, D, G, G, G, D, G**. This is a genuine connected native
three-variable computation, but it differs from the primary NAND-of-NAND
truth table, and the original readout's initial symbol already represents C.
We therefore do **not** relabel it as two composable NAND gates.

The direct-contact worlds consume **73 native rewrites** combined. Across
both witness families the archive contains **177 independently replayable
native interactions**. Every originally active pair is explicitly identified.

## 5. Causal interventions and ancestry qualification

All controls are constructed **before** running a separate native world:

| Pre-initialization intervention | Outcome in the 12-agent witness |
|---|---|
| Remove original source pair wire `(1,0)–(2,0)` | No native rewrites, output remains default delta |
| Remove first carrier-to-receiver wire `(3,0)–(2,2)` | No receiver-3 or third-input-9 interactions; output remains default delta |
| Remove receiver-to-C wire `(3,1)–(9,0)` | First receiver can react, but third input 9 is never consumed; output remains default delta |
| Remove C-to-hub wire `(9,2)–(11,0)` | Third input still reacts but output stays default delta |
| Remove output wire `(11,1)–(12,1)` | Register readout becomes free, so no terminal bit is decoded |

The source and bridge controls exclude merely parallel, unrelated
computation: delivering the native carrier into the connected receiver path
is necessary for downstream C activation in this constructed family.

**Ancestry detail:** in six of the eight composed worlds, the activation
ancestry of C's active pair includes the earlier receiver-3 rewrite. In the
GGG and GGD worlds, the C activation comes via another native-born branch
sharing the same earlier NAND-carrier production event; it is *not* a direct
descendant of receiver-3's rewrite. The source-to-receiver wire cut still
silences C in both worlds. This prevents claiming an isolated sequential
NAND-to-NAND connector where every causal path must traverse the receiver's
rewrite. The eight-agent direct-contact witness separately verifies literal
carrier-to-variable-gate contact.

## 6. Replay, robustness, and resource boundaries

The release records original states, every active pair, consumed symbols,
activation-parent event, new agent IDs, newly active pairs, exact rule name,
and before/after SHA-256 state digest. `g051_verify_package.py` independently
loads each original world through `Universe.from_state`, calls only the pinned
`Universe.rewrite`, and reconstructs both complete eight-case tables. It
checks both actual carrier birth events, the surviving register observations,
terminal quiescence, and 177 recorded events.

The scheduler robustness panel contains **768** comparisons under 16 agent
relabelings × 3 schedulers × 8 words × 2 constructions, plus **384** more
randomized-scheduler trials (24 × 8 × 2), all of which reproduced the
expected respective terminal symbols. These samples cannot prove general
confluence or support for arbitrary future external wiring.

The original founding six interaction rules remain unchanged, as do all
inherited G-050 files. All host initialization, symbol selection and complete
wiring occurs before native execution. No runtime packet injection, host
connection, agent allocation or pointer retargeting is performed. A finite
original seed and finite fuel are consumed. No new Shannon entropy, native
circuit replication, self-sustaining communication, independent agency or
living system is inferred.

## 7. G-052 — modular compositional isolation

**Can the full native NAND-of-NAND truth table be maintained when the second
stage is constrained to interact only with the first stage's single native-born
output carrier, and neither stage can influence the other through a collateral
shared branch?**

Require the same fixed initial readout for all inputs, a native-born output
in all eight branches (or an explicitly declared absence-as-zero protocol),
robust causal cuts and scheduler tests. Then attempt a four-NAND native XOR
network and prove gate-by-gate ancestry and resource bounds. This is the next
strict step toward a reusable mathematical logic library.
