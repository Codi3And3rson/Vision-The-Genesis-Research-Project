# Genesis Seed 0.49 — G-049: Native Computation of a Second Binary Message

**Experiment date:** 2026-11-23  
**Founding laws:** Unchanged six-rule `Universe.rewrite` interaction-combinator kernel.  
**Boundary:** Complete finite initial universe built by the host. Runtime invokes `Universe.rewrite` only; no host `new_agent`, `connect`, packet manufacture, contact, gate search, or retargeting.

## Abstract

G-048 established that source interactions inside a closed preconstructed net can manufacture and deliver native-born carriers, and that a single active pair can drive a prewired chain of 64 delta deliveries. It did not demonstrate a native computation that changes a message's value before delivery.

G-049 supplies a six-agent, six-wire **binary inverter**. Two counterfactual initial worlds differ only in the symbol of agent 2 (`gamma` or `delta`); all wire endpoints, other agent symbols, receiving port and readout interface are identical. There is exactly **one initial active pair** in each. Native rewriting of that pair changes the active topology, creates a later **opposite-symbol** carrier, and activates the *same receiving gamma agent*. A surviving delta register records distinct output states:

- `G` source → native-born `D` carrier; 3 total native rewrites.
- `D` source → native-born `G` carrier; 7 total native rewrites.

The second carrier is **computed from** the first source symbol. It is not independently generated new entropy, not a second discretionary choice, and not unbounded communication. G-049 is a positive result for finite endogenous transduction and a negative/unproven result for fully autonomous information innovation.

## 1. Exact source and receiving topology

Six original agents are created once, before native execution begins:

| ID | Symbol | Role |
|---|---|---|
| 1 | Gamma | Trigger/sender |
| 2 | Gamma **or** Delta | Only varied initial input |
| 3 | Gamma | Common original receiver |
| 4 | Delta | Surviving register/readout anchor |
| 5 | Delta | Internal helper |
| 6 | Gamma | Internal helper |

The entire initial wiring is held fixed across both input worlds:

```
(1,0) -- (2,0)    # only initially active pair
(3,1) -- (4,1)    # initially identical register token
(1,2) -- (6,0)    # gamma helper gate
(2,1) -- (5,0)    # delta helper gate
(3,0) -- (2,2)    # receiver principal to input auxiliary, not active
(6,2) -- (1,1)    # crossed auxiliary bridge
```

Initial `token(4,1)` is `linked(gamma, auxiliary 1)` in **both** worlds. Receiver 3 and register 4 are both connected to the source component. No other active pair exists at initialization.

## 2. Native mechanical derivation and provenance

### First input = Gamma

1. Native gamma–gamma annihilation consumes original agents 1 and 2. Its **crossed boundary rule** joins the principals of helpers 6 (gamma) and 5 (delta), creating a *new active pair*. It also carries the receiver principal toward the auxiliary of helper 6; no receiver event occurs yet.
2. Helper 6 (gamma) and helper 5 (delta) now undergo native gamma–delta **commutation**. Four replacement agents are born. A new **delta** principal appears at the helper auxiliary connected through the crossed route to the original receiver principal.
3. The resulting gamma–delta active pair consumes original receiver 3 and the *native-born delta carrier*. The anchored register survives and its readout becomes `linked(delta, principal 0)`.

This is an explicit 0→1→2 event-activation ancestry chain: source rewrite creates helper pair; helper rewrite creates receiver pair. Three native rewrites, eight native-born replacement agents, eight terminal agents.

### First input = Delta

1. Original agents 1 (gamma) and 2 (delta) undergo commutation. A **new gamma principal** appears at the original `(2,2)` boundary, already connected to receiver `(3,0)`.
2. The original gamma receiver and this *native-born gamma carrier* undergo gamma–gamma annihilation. Their effect differs from the G world's gamma–delta receiving reaction.
3. The other native active pairs triggered by the source's commutation drain under the original rules. The register ultimately stabilizes at `linked(gamma, principal 0)`. Its immediate post-receiver observation may differ from its final token; consequently the **quiescent terminal state** is the declared readout checkpoint, not the receiving event alone.

Seven native rewrites in the baseline schedule, 16 native-born replacement agents, eight terminal agents. Legal schedule permutations can move the receiver's event index, but its birth provenance, final symbol and complete rewrite count remain invariant in the tested configurations.

### Causal checks

Each archived rewrite records its active pair, the symbols of consumed agents, event-parent index, born agent IDs, new active pairs, before/after SHA-256 hashes, and the native rule name. A separate verifier starts with the archived initial state, invokes **only** the unchanged `Universe.rewrite`, checks every active pair, recomputes births and activation-parent relationships, and confirms the final register. In both worlds the receiver's other reactant was born during an earlier native rewrite and was never a host-added packet.

The first state-dependent change occurs at an original principal–principal pair; the later receiver pair did not exist at time zero. Both inputs choose the same inlet geometry and the same receiver and register identities.

## 3. Results and finite resources

| Measurement | G input | D input |
|---|---:|---:|
| Initial agents | 6 | 6 |
| Initial active pairs | 1 | 1 |
| Native rewrites to quiescence | 3 | 7 |
| Native-born replacement agents total | 8 | 16 |
| Terminal agents | 8 | 8 |
| Receiver reactions | 1 | 1 |
| Native-born second carrier | Delta | Gamma |
| Final delta-register observation | Delta principal 0 | Gamma principal 0 |
| Runtime host contacts | 0 | 0 |

The resource figures include native intermediate replacement agents and annihilations. The model begins with finite host-defined capacity and fuel; `Universe.rewrite` enforces both. The result is **not** a system that creates capacity or fuel autonomously.

## 4. Falsification and controls

| Intervention | G outcome | D outcome | Interpretation |
|---|---|---|---|
| No intervention | Native D recorded | Native G recorded | Successful finite inversion |
| Remove initial principal pair | No rewrite, unchanged register | No rewrite, unchanged register | A source event is necessary |
| Cut fixed receiver edge `(3,0)–(2,2)` | No delivery; unchanged register | No delivery; unchanged register | Source-only activity is insufficient |
| Cut crossed bridge `(6,2)–(1,1)` | No second carrier delivered | G carrier still delivered | Gamma computation needs helper path; direct delta input uses a separate causal route |
| Fuel below required rewrite count | Execution interrupted | Execution interrupted | Finite resource boundary |

A bounded panel independently replaces helpers 5 and 6 with all four gamma/delta symbol pairs, keeping the six initial edges unchanged and testing both first inputs. Only `(delta, gamma)` at helper positions `(5,6)` yields both the correct native-born opposite carrier and distinguishable terminal register states. This is **not** an enumeration of all other possible world geometries.

The selected seed arose from heuristic random candidate discovery followed by edge-subset reduction within a restricted candidate. Neither step proves six agents or six wires are universally minimal.

## 5. Relabeling and scheduling invariance

The two values and exact terminal tokens are preserved across 96 combined relabeling/scheduler comparison trials (16 relabelings × three schedulers × two initial symbols). Native rewrite counts are unchanged: three and seven. In the D world, multiple newly activated pairs may coexist, so a different legal scheduler can execute the receiver at a different event index. The terminal readout and the native ancestry of its carrier remain stable under the tested schedules.

## 6. Determinism and information: what was **not** discovered

The experimental design compares two different initial worlds, differing in a **host-selected initial symbol**. Consequently, the later message is not independent of the initial condition. Let `B₁` be the initial symbol and `B₂` be the terminal native carrier symbol. For this circuit,

`B₂ = NOT(B₁)`, hence `H(B₂ | B₁) = 0`.

A closed deterministic world under a fixed deterministic scheduler does not manufacture Shannon entropy conditionally independent of its complete initial state. The fact that the output is a newly created physical (graph) carrier is **different** from claiming a new statistically independent decision. External random scheduling would supply an extra environmental variable and is not evidence of spontaneous autonomy. The fact that the output remains stable under the tested scheduling variations strengthens the native-causality interpretation, but does not change this distinction.

G-049 therefore satisfies a useful **partial** G-049 milestone: a later, causally computed and natively delivered second symbol, with unchanged initial route geometry. It does not satisfy a stronger interpretation requiring a second *independently chosen* input, an open-ended stream, native resource acquisition, or a living computational inhabitant.

## 7. Reproducibility and audit boundary

The complete five-group regression suite passed **1,314/1,314** tests, including **62** new targeted G-049 tests. The G-049 verifier independently replays **10** native rewrites.

`python -m unittest -q test_g049` tests construction, source/readout invariants, both native paths, event ancestry, cut controls, a four-configuration helper panel, resource limits, scheduling/relabeling invariance, independent event replay, and tamper rejection. `python g049_verify_package.py --full` recomputes every G-049 experiment, verifies release integrity and pinned founding modules, and compares the regenerated results with the archived JSON.

No original `genesis_kernel.py` file, founding rule, or inherited G-048 source has been changed. The complete release archive contains the original research history and new G-049 experiment files. The verifier never silently converts host intervention into a native event.

## 8. Next falsifiable objective — G-050: Compositional endogenous logic

**Can two independently chosen initial bits be combined inside a single closed native circuit to compute one later gamma/delta carrier whose value depends on both inputs?**

The proposed test must use exactly the same wire geometry for all four `GG`, `GD`, `DG`, and `DD` worlds, vary only two declared initial source symbols, and require a single causally connected logic path with common recipient and surviving register. Success should include a nontrivial two-input truth table (ideally XOR), source-cut counterfactuals proving both inputs causally necessary, native carrier-birth provenance, scheduler/relabeling invariance, finite resources and no post-init host contacts.

A native two-input computation would demonstrate a stronger form of compositional processing than G-049's unary inversion. It would still not imply spontaneous independent entropy, self-renewing memory, or life.
