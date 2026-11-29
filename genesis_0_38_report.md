# Genesis Seed 0.38 — G-038: Terminal-State Normalization

## Abstract

**Finding 1 — exact fixed-receiver obstruction.** The selected G-037 circuit decodes four two-message words into four distinct terminal observations. In GD and DG the same surviving receiver's auxiliary port 2 is joined to a principal port of another agent. That connection cannot change under any number of **native-only** rewrites while the receiver survives and no host/environment operation edits that connection. This is a consequence of principal–principal-only activation. Thus post-terminal normalization of **these exact locked states at the same receiver port** is impossible under the founding laws and stipulated non-intervention boundary. This is **not** a general impossibility theorem for other circuits, different receivers, or alternate readout protocols.

**Finding 2 — bounded pre-lock alternatives.** An exhaustive fixed-family survey checked all **285,568** labeled internal packet matchings for a four-agent second packet (one gamma/delta input, three gamma/delta helpers, identical geometry for both input values) on the original G-037 relay circuit. **221,824** designs gave valid quiescent results for all four message words; **153,866** produced four distinct readouts; **8,052** yielded four distinct readouts changed by the second input for all four words; **none** gave four distinct **and all-mutable** readouts. The maximum number of mutable readouts within any valid design was **three of four**. A further seeded 20,000-attempt five-agent family and 168 two-relay-placement survey found no full solution under their respective restrictions.

G-038 therefore does **not** demonstrate a sustained two-message decoder or third-message gate. The founding kernel is unchanged, and all packet creation, packet contact, diagnostic insertion, and original relay construction remain host operations.

## The precise two-message terminal truth table

| Word | Receiver auxiliary port 2 | Port class | Receiver alive? | Native active pair left? | Third usable input proven? |
|---|---|---|---|---|---|
| Gamma–Gamma | Gamma auxiliary 2 | Mutable auxiliary | Yes | No | No |
| Gamma–Delta | Delta principal 0 | Absorbing principal | Yes | No | No |
| Delta–Gamma | Gamma principal 0 | Absorbing principal | Yes | No | No |
| Delta–Delta | Gamma auxiliary 1 | Mutable auxiliary | Yes | No | No |

Port 1 of the same receiver is connected to delta auxiliary 1 in all four states; moving the readout there would erase the four-word distinction in this circuit. All four worlds are quiescent after two messages; there is no native rewrite available without further host/environment input.

## Formal fixed-receiver absorption lemma

**Statement.** Let `R` be an arity-2 surviving receiver agent and let `(R, i)`, `i ∈ {1,2}`, be wired to `(P,0)`, where `(P,0)` is another agent's principal port. Assume future changes consist solely of native interaction-combinator rewrites and `R` remains present. Then `(R,i)` remains wired to `(P,0)` and its intrinsic output observation remains unchanged for as long as those assumptions hold.

**Proof.** An agent can be consumed only by a native rewrite involving its principal port in a principal–principal active pair. The principal `(P,0)` is already connected to `(R,i)` where `i` is auxiliary; it therefore cannot be in an active principal–principal pair. `P` cannot be consumed. `R` is assumed to survive, so it cannot be consumed either. Every native rule changes only the wires incident to consumed active-pair agents, plus new agents created at the replacement interface. Neither endpoint of the `(R,i)`–`(P,0)` edge is consumed, hence that edge cannot be detached or rewired. By induction over any sequence of native rewrite steps, the edge and the `symbol(P), peer_port=0` observation remain constant. QED.

This does not apply to an externally disconnected or rewired port, a consumed receiver replaced by a new logical receiver, or a different readout location. It does not forbid pre-lock architectures from behaving differently.

### Native-rule controls

For each locked terminal word, the experimenter **externally added** an isolated active pair of each of the six types: gamma–gamma, delta–delta, gamma–delta, gamma–epsilon, delta–epsilon, and epsilon–epsilon. The original `Universe.rewrite` was then applied exactly once. Across **12 independently replayable native rewrites**, neither locked receiver observation changed. These controls illustrate the lemma but are not needed for its mathematical proof; the insertion of control agents is deliberately labeled host-side.

## Complete four-agent packet survey

- Circuit: exactly the prebuilt two-relay G-037 world, including native input-dependent selection of the original primary/alternate successor.
- External second packet: variable gamma/delta message agent plus **three** fixed gamma/delta helper agents.
- Total noncontact ports: 11 (two message auxiliary ports; three principal/auxiliary ports per helper).
- Internal geometry: **every labeled partial matching** of 11 ports, `35,696` shapes for each of the eight helper-symbol triples; no host changes between first and second messages.
- Disallowed: an active helper principal–principal pair **before contact**, which would cause the packet to compute before it entered the source circuit. This removes 62,880 cases.
- Native action: exactly `Universe.rewrite`, drained up to 110 steps after a **host-built**, fixed-format contact with the sole selected gate.
- Each candidate assessed against all four words with independent worlds reconstructed from the same prebuilt initial circuit.

| Metric | Total |
|---|---:|
| All helper-symbol and shape candidates | 285,568 |
| Dormant packet layouts | 222,688 |
| Valid, quiescent four-word outcomes | 221,824 |
| Invalid, over-horizon or nonquiescent layouts | 864 |
| Four distinct final receiver observations | 153,866 |
| Four distinct observations and four second-input changes | 8,052 |
| Four distinct observations **and four mutable outputs** | **0** |
| Maximum mutable outputs in one valid four-word candidate | **3** |

Note that the `any_third_gate` diagnostic in the machine-readable results merely asks whether **one of the two original successor agents** has a free principal after at least one test word. It is **not** evidence of a newly generated third gate or of three-message communication. No all-four-word third-input protocol was demonstrated.

This is a complete enumeration for the explicitly restricted packet family, **not** all possible Genesis circuits, all possible packet sizes or all input interfaces. `epsilon` helpers are outside the enumerated helper-symbol alphabet.

## Additional out-of-family controls

**Two-relay placement survey:** 168 legal combinations of original gate auxiliary ports and distinct free non-gate auxiliary endpoints were attempted. Of these 86 yielded valid four-word tests; only one produced four distinct, changed readouts (the original G-037 relay geometry). No arrangement had four mutable and distinct readouts. Sixty had four mutable outcomes but not four distinguishable ones; thus *mutability alone* cannot be treated as successful decoding.

**Five-agent sample:** Two independent reproducible samples of 10,000 packet geometries each, using one variable message symbol and four gamma/delta helper agents, with 1–7 randomly paired internal edges. Valid four-word outcomes numbered 7,372 and 7,414 respectively. Each cohort's maximum was three mutable outputs. Neither found four mutable and distinguishable readouts. This is a **sample**, not an exhaustive search for five-agent packets.

**Four-agent random control:** Two independent 2,500-attempt random surveys and all 208 extensions of the G-037 packet by a fourth agent are retained in `g038_results.json`, separate from the exhaustive 285,568-design enumeration.

## Causality and resource provenance

The experimenter is responsible for the initial circuit architecture, the first input symbol assignment, initial carrier contact, each second packet's construction and its physical contact. During every run, the mathematical state then changes solely through the six original `Universe.rewrite` rules. Adding a diagnostic active pair *after* terminal decoding is **not** a native creation or a spontaneous repair. Neither external manufacturing nor an experimenter-provided new receiver is counted as a successful result.

The source files from Seed 0.37 and the original `genesis_kernel.py` are hash-pinned. The complete numeric search and the twelve native controls are reproducible through `g038_verify_package.py`.

## Conclusion and next falsifiable hypothesis — G-039

The exact GD and DG fixed-receiver principal locks cannot be repaired **after the fact** by native computation alone. Further progress must happen **before** principal locking, or through a properly declared change of logical receiver rather than a claim that a fixed receiver survived.

G-039 should investigate **pre-lock signal diversion**: can an active decoder route the second input into distinct auxiliary-to-auxiliary receiver outputs *before* any principal lock is formed, and expose a third gate for all four two-message words? The acceptance test must include all four words, a fixed predeclared interface, actual native second and third causal changes, and no host-side rewiring after initial construction.

No claim of independent life, intelligence, self-repair or autonomous sustained communication follows from G-038.
