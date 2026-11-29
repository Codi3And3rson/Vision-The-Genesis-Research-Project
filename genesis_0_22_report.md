# Genesis G-022 — Input-Gated Communication

**Research status:** completed finite-circuit experiment, not autonomous communication.

**Baseline:** Seed 0.21, with every inherited Python module preserved byte-for-byte. All local transformations use `genesis_kernel.Universe.rewrite` and its original six interaction-combinator rules. The mathematical construction is an engineered witness, not a spontaneously discovered inhabitant.

## Question

Can a separate, externally supplied mathematical input object **trigger** an otherwise dormant, preconstructed annihilation circuit without the experimenter directly connecting its internal principal ports, while preserving the same receiver across at least seven input events?

G-021 achieved extended receiver changes through a preactivated cascade or laboratory-selected contacts between internal principal ports. It did not demonstrate independently supplied symbol packets. G-022 replaces those internal external contacts with an input-controlled, original-law gate.

## Construction

For each stage of an eight-stage G-021 dormant ladder, add one gamma or delta **gate** agent. Connect its two auxiliary ports to the two free principal ports of that stage's matching pair. Its own principal port remains free as a designated input socket. There are no active pairs in the assembled world.

An external **packet** is a single gamma or delta agent whose auxiliary ports 1 and 2 are joined to each other as a loop. The laboratory introduces this packet and connects its principal port to the designated gate's principal port. This attachment is **not** itself one of the six original laws, and it is recorded as an `external_packet` event. The loop is part of the supplied packet's graph geometry, assembled externally before contact.

When the packet symbol matches the gate symbol, a **native same-symbol annihilation** joins the gate's two auxiliary boundary endpoints. Because the packet's own auxiliary ports are joined in a loop, those boundary endpoints fuse, creating a native principal-to-principal connection between the two stage agents. A *second* original-law annihilation consumes that stage's pair, changing the surviving receiver's auxiliary-port token. After the pair is consumed, the receiver's port still terminates in another auxiliary port; thus it remains structurally changeable.

The experimental source protocol selects the **next preassigned socket** each round. It does not autonomously route a packet to the correct gate. The gate sequence can be preconstructed as uniform gamma, uniform delta, or alternating gamma/delta. The circuit's response sequence is therefore largely encoded in its prebuilt stages; it is **not** an arbitrary message decoder.

## Measured results

- **Seven matching packets:** seven receiver changes in one persistent graph, **14 native rewrites**, seven separately logged external packet attachments, no manual internal principal-principal connections. One additional unused gate remains available in the eight-stage circuit, and the receiver is still joined auxiliary-to-auxiliary after round seven.
- **24 constructed circuits:** all construction combinations of 7, 8, 12, 32, 64, and 96 stages; uniform/alternating gate patterns; gamma/delta initial symbols. Each completed its configured matching-packet sequence with exactly two native rewrites per packet and a surviving, mutable receiver. The 96-stage cases record **96 inputs and 192 native rewrites**; these are finite staged circuits.
- **14 round-level counterfactual panels:** seven stages each for initial gamma and initial delta circuits. For each state before its next accepted input, compare matching gamma/delta input, the other binary symbol, epsilon, a same-symbol packet without the self-loop, and no input. Every matching input changes the receiver to its expected auxiliary-to-auxiliary token. Nonmatching symbols do **not** produce that same token; epsilon causes an absorbing principal-port output in the tested panels. A bare packet lacking the loop and the no-input control leave the receiver's observed token unchanged.
- **256/256 numerical-ID renamings** preserve the recorded receiver-token/rule sequences in four selected circuits. **48/48 scheduler checks** (min/max/random) preserve the corresponding results under the chosen simulation settings.
- **Ablations:** injecting a matching packet at the second gate before activating the first does not change the receiver; severing a gate's auxiliary-to-stage connection prevents that gate from advancing the receiver. These confirm the importance of both pathway geometry and explicit socket selection.
- **Replay:** four independently replayed histories, comprising 38 external packet attachments and **76 native rewrites**. Every event has a state hash and hash-linked predecessor. The replay reconstructs each packet with native graph operations and applies the original `Universe.rewrite` for all local rewrites.

All quantitative values are stored in `g022_report.json` and `g022_archive.json`, and can be regenerated or verified with `g022_verify.py --full --manifest`.

## Why this does not establish a general channel

1. **Finite construction:** all gates and stage pairs exist beforehand; each successful packet consumes its gate and pair. No source replenishment, material regeneration, or self-maintaining oscillator was observed.
2. **Addressed sockets:** the laboratory selects an individual free principal port for each successive packet. An invariant, single external source socket has **not** been demonstrated.
3. **Predeclared type matching:** a gamma packet works at a gamma gate, and a delta packet at a delta gate. Other symbols typically divert or lock the output instead of delivering an independently decoded, reversible alternative message. Seven *arbitrary* gamma/delta/epsilon inputs cannot yet be communicated reliably.
4. **External preparation:** packet creation, auxiliary self-loop wiring, and input attachment are controlled interventions, not spontaneous environmental encounters.
5. **Externally observed readout:** the receiver's native `(peer symbol, peer port)` state is passively measured. This is a bona fide graph port state, but the receiver does not autonomously emit a message or interpret a semantic encoding.

## Decision and next test

**G-022 passes its limited target:** at least seven separate, loop-bearing input packets can activate seven native receiver changes in one world, leaving an auxiliary-to-auxiliary connection and a spare prebuilt gate. The construction is qualitatively different from G-021's externally joined internal pairs, but remains finite and externally addressed.

**G-023 target:** one fixed external input socket, with freely varying packet symbols, independently decodable outputs, and native preservation or renewal of the receiver and input route. Ablate any externally selected gate-index policy and prove the result survives alternative-message controls, node-ID renaming, and arbitrary input order. Maintain the original kernel as the strict reference.
