# Genesis Scientific Report — G-026

**Experiment:** Native Binary Decoding at a Fixed Receiver  
**Status:** Minimal one-use binary decoder demonstrated; reusable decoder **not** demonstrated.  
**Reference:** Genesis Seed 0.25, same six original native rewrite laws.

## Research objective

Test whether a *single fixed graph input* can process gamma or delta and produce two distinguishable **native symbol tokens at the same surviving receiver**. Unlike G-025, the first milestone does not also require a ready-to-reuse inlet. The ultimate goal (seven messages, all 128 binary words) is explicitly not satisfied by a one-use decoder.

## Predeclared minimal pass criteria

1. The gamma and delta arms start from identical graph topology, with the same receiver and packet/helper wiring. Only the packet's principal agent symbol differs.
2. The receiver's monitored auxiliary-1 port is not directly changed by input attachment.
3. Native rewrite rules, without external graph manipulation, change the receiver's token in both arms.
4. The final receiver tokens are both linked, carry **different intrinsic agent symbols**, and differ from the quiescent no-input state.
5. The same receiver survives; no input and no contact controls produce no native rewrites; disconnecting the gate-to-receiver link prevents output delivery.

## Minimal decoder construction

Initial circuit contains a **delta receiver** and a **delta gate**. Receiver auxiliary-1 is linked to gate auxiliary-1. The gate's principal is free. The gamma/delta input packet has a **fixed delta helper** connected to packet auxiliary-1, while packet principal connects to the gate principal at the same port, irrespective of which input is supplied.

No artificial repair, message-emission procedure, receiver replacement, or input-specific wiring occurs. The environment attaches the packet once at the declared principal port, analogous to G-024's dock.

| Case | Receiver before | Receiver after | Native rules | Survives |
|---|---|---|---|---|
| Gamma input | Delta auxiliary-1 | **Gamma principal-0** | gamma-delta, delta-delta | Yes |
| Delta input | Delta auxiliary-1 | **Delta principal-0** | delta-delta | Yes |
| No input | Delta auxiliary-1 | Delta auxiliary-1 | None | Yes |
| Gamma, no contact | Delta auxiliary-1 | Delta auxiliary-1 | None | Yes |
| Delta, no contact | Delta auxiliary-1 | Delta auxiliary-1 | None | Yes |
| Gamma, receiver link cut | Free | Free | gamma-delta, delta-delta | Yes |
| Delta, receiver link cut | Free | Free | delta-delta | Yes |

The gamma and delta tokens are **native neighboring agent symbols and port numbers**, not hashes or visual labels. Both paths require the packet agent to engage in a native principal-to-principal rewrite. In the delta arm, the fixed helper becomes the receiver's output partner; in the gamma arm, a new gamma arising from commutation becomes its output partner.

## Bounded design survey

Enumerated **56 compact designs**, varying: gate gamma/delta; fixed helper gamma/delta/epsilon; which of the packet's two auxiliaries attaches to the helper; which gate auxiliary attaches to the receiver; and the helper's legal port index. Both gamma and delta were run from the same unmodified base graph for each design, for **112 input-arm executions** plus corresponding no-input controls.

| Metric | Count |
|---|---:|
| Distinct compact designs evaluated | 56 |
| Gamma/delta arms evaluated | 112 |
| Designs meeting minimal one-use decoder criterion | **12** |
| Minimal decoders leaving both outputs mutable | **0** |
| Node-ID relabel trials on selected decoder | 64/64 |
| Rewrite-scheduler checks on selected decoder | 48/48 |
| Independently replayed experimental arms | 7/7 |

The 12 are related variations of a small template, **not independent discoveries of twelve organisms or independently verified reusable communication circuits**. The survey is exhaustive only within the explicitly parameterized small family.

## Causal verification

The controls show the receiver cannot infer input merely because a packet was externally attached. With input disconnected, no rewrite occurs and its token remains unchanged. Cutting the only receiver-gate edge permits internal native computation but prevents the signal from reaching the receiver. The decoder output is invariant under 64 sampled numeric-agent-ID relabelings (with graph topology preserved), and the result is stable under minimum-ID, maximum-ID, and sampled-random native scheduling.

Seven experimental histories record initial state, input attachment state, every native pair/rule, token after every rewrite, per-step hashes, and final graph. `python g026_decoder.py verify` independently reconstructs them and recomputes the bounded design survey.

## Limitations

**No seven-message universal communication has been demonstrated.** The reader receives **one** gamma/delta distinction. In both arms, the receiver's monitored auxiliary-1 port ends attached to a principal port, an absorbing configuration under the unchanged laws as long as those agents survive. Neither arm retains a mutable output at that port. The assay observes a native port token; no autonomous agent interprets or emits the message. The helper and input are externally supplied. No self-maintenance, autonomous intelligence, reproduction, or independent inhabitants are inferred.

## Next objective — G-027

Compose a native binary decoder with the existing gate-renewal mechanism **without sacrificing the output's mutability**. Start with two consecutive gamma/delta messages and require all four binary words, identical fixed spatial dock, stable receiver, no input-specific gate selection, and distinct native output tokens. Only if that passes should we expand to the full 128 seven-message words.
