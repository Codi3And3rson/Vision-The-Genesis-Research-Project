# Genesis Seed 0.50 — G-050: Two-Input Native NAND Computation

**Date:** 2026-11-23  
**Kernel:** Unmodified `genesis_kernel.py` from Genesis Seed 0.1; six interaction-combinator rules.  
**Scope:** Finite closed initial universe; only `Universe.rewrite` after initialization.  
**Acceptance:** Two independently varied initial symbols, four identical-wiring counterfactual worlds, a native-born computed carrier, a common recipient, surviving register, strict causal provenance, explicit resource accounting and robustness.

## Abstract

G-049 established a one-input, native-born binary inverter. G-050 constructs a **genuinely two-variable NAND circuit**, which does not merely invert, repeat or select one input. It has **eight original agents**, **nine wires** and **one initial active pair**. Exactly two initial symbols, on agents 2 and 6, vary independently across the four binary combinations. Every input reaches the *same original receiver*, agent 3 (delta), through a **later native-born principal carrier**, with no host interaction after initial construction. The common register, agent 4 (delta), survives with its auxiliary-port-1 observation linked to the principal of a **native-born agent** that carries exactly the NAND output.

With gamma=1 and delta=0, the output is `NOT(A AND B)`: `GG→D`, `GD→G`, `DG→G`, `DD→G`. The complete truth table is enumerated and both source symbols are causally necessary by controlled variation of the other. The result is mathematical two-input compositional computation inside a prebuilt finite world. It does *not* establish spontaneous entropy, circuit self-construction, recurring packet delivery or computational life.

## 1. Fixed initial net

Eight original agents (initial role, fixed/variable symbol):

| ID | Agent symbol | Role |
|---|---|---|
| 1 | gamma | Initial trigger |
| **2** | **gamma or delta** | **Input A** |
| 3 | delta | **Common receiving agent** |
| 4 | delta | **Surviving output register** |
| 5 | delta | Internal helper |
| **6** | **gamma or delta** | **Input B** |
| 7 | delta | Second-stage relay |
| 8 | gamma | Second-stage relay |

The **same nine connections** are installed before native execution in every world:

```
(1,0) -- (2,0)    # the only initial active pair
(3,1) -- (4,1)    # shared, initially identical register token
(1,2) -- (6,0)    # second-input principal route
(2,1) -- (5,0)    # delta helper principal route
(3,0) -- (2,2)    # receiver's unchanged principal inlet
(6,2) -- (1,1)    # crossed source bridge
(5,1) -- (7,0)    # second-stage delta relay input
(6,1) -- (8,0)    # second-stage gamma relay input
(5,2) -- (7,2)    # bridge to output construction
```

No initial pair besides `(1,2)` is active, including input B, which is initially held at the auxiliary connection from the trigger. The receiver 3 and register 4 are the same original agents in every world. The initial observation at `(4,1)` is `linked(delta, auxiliary 1)` in all cases. Capacity is 180, fuel is 150, and no mutation operation other than `Universe.rewrite` runs after this point.

## 2. Full native NAND truth table

| Inputs (A, B) | First native source rule | Native-born receiving carrier | Terminal register at (4,1) | Rewrites | Native births | Maximum live agents | Terminal agents |
|---|---|---|---|---:|---:|---:|---:|
| GG | gamma–gamma | delta | `linked(delta, principal 0)` | 7 | 16 | 10 | 10 |
| GD | gamma–gamma | gamma | `linked(gamma, principal 0)` | 4 | 8 | 8 | 8 |
| DG | gamma–delta | gamma | `linked(gamma, principal 0)` | 17 | 48 | 22 | 22 |
| DD | gamma–delta | gamma | `linked(gamma, principal 0)` | 9 | 24 | 16 | 14 |

Each row is a **distinct complete initial universe**, not four new bits injected into one running universe. The port wires, number of original agents, constant agent symbols, register, runtime resources, and initial contact structure are identical in all four counterfactuals. Only the original agent 2 and agent 6 symbols are varied.

The fixed original delta receiver 3 interacts **exactly once** in each world with a carrier created by an earlier original native rule. The carrier symbol is delta iff `A=B=gamma`, otherwise gamma. Its birth precedes delivery in every case. The receiver is consumed during this computation; the dedicated original delta register 4 survives. At quiescence the register's peer is a **native-born agent's principal port**, and its symbol equals the received NAND result. The terminal register is therefore a stable causal readout, not an inert pointer, a reused initial token, or a self-loop.

## 3. Branch-by-branch causal explanation

- **GG (7 rewrites):** Original `(1,2)` gamma–gamma pair annihilates, exposing the helper delta(5)–gamma(6) active pair. Their native commutation creates a **delta** agent at the receiver principal. Original receiver delta(3) then annihilates with this **native-born delta**. Subsequent native work settles, leaving the register linked to a **born delta principal**.
- **GD (4 rewrites):** The original gamma–gamma pair releases helper 5(delta)–6(delta). Delta–delta annihilation connects the formerly dormant delta(7) and gamma(8) relay principals. Their gamma–delta commutation creates a **gamma** carrier at the same receiving principal. Original receiver delta(3) commutes with that **born gamma**, leaving the register linked to a **born gamma principal**.
- **DG (17 rewrites):** The initial original gamma(1)–delta(2) commutation produces a **gamma** carrier at the fixed receiver principal immediately; receiver 3 reacts at rewrite index 1. Other active pairs resolve under the original kernel and do not erase the receiving result. The register ends linked to a **born gamma principal**.
- **DD (9 rewrites):** The first gamma–delta source commutation again creates a **gamma** carrier at the receiver; the second input alters the subsequent relay computation and resource cost. After all native pairs settle, the register remains linked to a **born gamma principal**.

The detailed event archive records every pair, pre-interaction symbols, native rule, birth identifiers, newly activated pairs, activation-parent event, and before/after state digest. The independent replay begins from each exact archived initial state and recomputes all four worlds without consulting the experiment's derived output labels.

## 4. Explicit two-source causality

The output is not a function of input A alone, because fixing `A=G` and changing `B` changes the output: `GG=D` versus `GD=G`. It is not a function of B alone, because fixing `B=G` and changing `A` changes the output: `GG=D` versus `DG=G`. This is the operational meaning of **two independently relevant initial variables** in the finite counterfactual family.

Additional host-made **separate control worlds** sever one original wire *before* native execution; the running universe still receives no intervention:

| Pre-initialization control | Observed consequence | Causal interpretation |
|---|---|---|
| Remove original `(1,0)–(2,0)` trigger | All four worlds quiescent from the start; no receiver event; readout unchanged | The original source interaction is required |
| Remove `(3,0)–(2,2)` receiver path | Source-side rewrites still occur, but no receiver event; readout stays `linked(delta, auxiliary 1)` | Source activity alone is not information delivery |
| Remove `(3,1)–(4,1)` readout edge | Receiver computation may occur, but register observation remains free | A surviving recording connection is required |
| Remove input-B principal route `(1,2)–(6,0)` | GG and GD stop after the first source rewrite, with no receiving event | Second-input connection is needed for those branches |
| Remove second-stage relay `(5,1)–(7,0)` | GD no longer delivers a gamma carrier | The GD-specific relay is necessary |

The native rule application sequences are not universally invariant under *every mathematically possible* scheduler, but the tested interventions and scheduling cohort support the stated finite construction. The controls must not be confused with in-universe agents deciding to cut wires: the interventions are separate host-defined experiments.

**Rejected apparent successes.** A simpler modification of the inherited six-agent G-049 inverter superficially produced an XOR-like four-row symbol table, but one branch left the register attached to an original auxiliary port without a receiver reaction. A separate exploratory topology produced a two-input-dependent terminal readout through an original register self-loop. Neither satisfied the required *native-born carrier and native-born principal readout in every branch*, so neither was promoted as a G-050 result. The eight-agent NAND circuit passes both stricter tests. This constructive discovery is **not** a claim of an exhaustive design search or minimal agent count.

## 5. Independent verification and robustness

The experiment records **37 native rewrites** over the four baseline worlds (7+4+17+9). The independent verifier checks every recorded event's exact active pair, consumed symbols, causal activation ancestry, born IDs, newly active pairs, rule, and before/after SHA-256 state hash. It also checks final state equivalence and proves by replay that each terminal peer and each receiver carrier was **born after time zero**.

The robustness panel includes **384** scheduler/relabel comparisons (four input words, 32 deterministic relabeling seeds and three scheduler modes), plus **160** additional randomized scheduler trials, with no observed value, native ancestry, or rewrite-count failures. These are *sampled* robustness results, not a proof of termination or confluence for arbitrary graphs or schedules.

All source modules and files inherited from the checksummed G-049 package are preserved byte for byte. The SHA-256 manifest excludes only itself; the pinned founding source integrity verifies all 120 earlier Python modules. The **complete regression suite passed 1,366/1,366 tests** across five independent, nonoverlapping groups: early 330, middle 143, recent A 145, recent B 172, and recent C 576. These include **52 G-050-specific unit tests**, as well as the earlier 1,314 tests. Per-group outputs are retained as `G050_REGRESSION_*.log` and `g050_regression_groups.json`.

Use:

```bash
python g050_nand.py
python -m unittest -q test_g050
python g050_verify_package.py --full
```

The full regression evidence is retained with the release; the independent verifier also checks all archived native event ancestry and source-file digests. After packaging, the ZIP is tested from a clean extraction.

## 6. What NAND enables—and what it does not establish

NAND is **functionally complete for ordinary Boolean logic**: in conventional Boolean circuits, it can be composed to construct NOT, AND, OR, XOR and arbitrary finite Boolean functions. G-050 demonstrates *one* native NAND transducer. It does not yet demonstrate that the surviving register's gamma/delta principal peer can be wired into another such transducer without consuming it incorrectly or requiring a host-produced packet. The ability to reuse this mathematical **output as a composable input** requires direct experimental verification rather than an assumption based solely on Boolean algebra.

The source symbols for both bits are externally chosen *at initialization*. For a deterministic rewrite schedule, any final observation is determined by the initial net. Therefore `H(output | complete initial state, schedule)=0`: this circuit creates neither independent new Shannon entropy nor independent agent choice. It also consumes a finite initially allocated circuit and does not automatically synthesize or reproduce further gates. The results establish finite two-input computation, **not** autonomous problem solving or life.

## 7. Next falsifiable objective — G-051: Composable native NAND networks

**Can an output carrier generated by one native NAND gate directly participate as an input in a second native NAND gate, without any host-side contact after initialization?**

The first experiment should construct a two-stage, same-initial-wiring network with multiple initial input variables, show that a first gate's **native-born output** causally triggers a second gate, and verify a truth table that cannot be explained by a single standalone NAND. Where feasible, synthesize native XOR from four NAND operations, but count all prebuilt agents, wire topology, fuel and any routing supplied by the host before initialization. Compare direct wire coupling to merely observing two independent gates. Require ancestral proof that the second gate consumes the first gate's **native-born** output, causal cuts, schedule/relabel stability, and quiescent output recording.
