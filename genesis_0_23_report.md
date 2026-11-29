# Genesis G-023 — Receiver-Relative Input Routing and the Fixed-Socket Obstruction

**Status:** completed controlled intermediate result; **universal mathematical input interface NOT demonstrated**.

**Baseline:** Genesis Seed 0.22. All 73 inherited Python modules, including `genesis_kernel.py`, are unchanged byte-for-byte. Only the original six native rewrite rules are used. Packet preparation and attachment remain externally controlled events.

## Hypothesis

Can the experimenter stop addressing each successive gate by a preassigned index while retaining one persistent receiver and seven consecutive, distinguishable input-dependent responses? Is that sufficient for arbitrary binary words through a single fixed socket?

G-022 attached loop-bearing gamma/delta packets to `gates[i]`. G-023 instead reads the **same receiver auxiliary-1 port** after every round and follows precisely two existing native edges:

1. `receiver.aux1 -> current_stage_agent.aux1`
2. `current_stage_agent.principal -> current_gate.aux1`

The experimenter then attaches a freshly prepared input packet's principal port to the discovered gate's free principal port. No stage number or stored gate list is supplied to the resolver. Importantly, **the packet still attaches to a different physical agent after each successful round**. This is a state-relative external routing algorithm, not an interaction-combinator rule or an autonomous input interface.

## Experimental results

- **16 matched construction comparisons** (8, 12, 32, and 64 stages; uniform/alternating gates; gamma/delta initial symbols): the receiver-relative controller agrees exactly with G-022's externally addressed baseline, including full final world state hashes. The comparisons cover **464 native receiver responses** in total.
- **512 exhaustive seven-message trials:** all 128 possible gamma/delta words were tested against each of four prebuilt gate patterns. Exactly **4** trials achieved seven consecutive receiver changes and left an additional gate accessible; these four are *precisely* the sequences already encoded in the four gate patterns. The remaining **508** produced an absorbing receiver port after their first incompatible input and could not finish all seven rounds.
- **256/256 node-ID relabel checks** preserve matched-word receiver events and the accessible next socket, even when numerical agent IDs change.
- **96/96 scheduler checks** (min/max/sampled random, across four circuit patterns) reproduce matched-word traces.
- **Physical-socket control:** attaching a packet principal-to-principal to the free principal of a gate consumes that gate in the first original-law rewrite. The **same physical gate ID cannot receive a second message**. Attaching a packet principal to a surviving receiver's free auxiliary port instead leaves an absorbing principal-terminated connection and does not create a native active pair. These are scoped obstructions for the tested single-packet attachment protocol, not an impossibility theorem for every possible abstract interface.
- **Replay:** four hash-linked experimental world histories cover **27 external packet attachments and 58 original-law rewrites (85 events)**. An independent verifier reconstructs all external packets and replays each native rewrite directly with `Universe.rewrite`, using its own local socket resolver.

### Failure distribution in exhaustive 7-input assay

| Consecutive qualifying receiver responses | Trial count |
|---:|---:|
| 0 | 256 |
| 1 | 128 |
| 2 | 64 |
| 3 | 32 |
| 4 | 16 |
| 5 | 8 |
| 6 | 4 |
| 7 | 4 |

The result is specific to four **engineered** gate patterns and the specified externally prepared packet format; it cannot be extrapolated to spontaneous intelligence, autonomous communication or every possible interaction-combinator net.

## Why the objective remains unmet

1. **Not one physical socket.** The receiver ID is stable, but packet attachment changes from one gate principal to the next. The controller inspects evolving native graph structure and performs an external attachment. It does not make packets meet a fixed inlet by native physics.
2. **No arbitrary bitstream.** The gate type of each stage predetermines which of gamma/delta can activate it without locking the receiver. Exactly one seven-symbol word per circuit pattern passed; unmatched inputs were not decoded and accepted for continued operation.
3. **No regenerative substrate.** A working stage consumes its gate, pair, and packet, revealing a prebuilt successor. No new stages are manufactured by the mathematical world.
4. **Output remains externally read.** The receiver is an actual native agent, but an observer interprets the token connected to one of its ports. The system does not autonomously transmit the message elsewhere.
5. **Physical-port obstruction is protocol-specific.** The fact that principal-principal rewrites consume both nodes does not rule out a *logical* inlet carried by successive agents, nor a different packet geometry, nor an environmental contact mechanism. Those require new independent tests.

## Reproduction

From the unpacked directory:

```sh
python -m unittest discover -q
python g023_interface.py experiment --out g023_report.json
python g023_interface.py archive --out g023_archive.json
python g023_verify.py --full --manifest
```

The source hash baseline is stored in `SOURCE_INTEGRITY_0_22.json`; the release manifest in `G023_FILE_MANIFEST.json`. The independent archive verifier does not call the original `run()` or source-selection functions under test.

## Decision and G-024 objective

**G-023 demonstrates reproducible, label-independent, receiver-relative *external* selection of each successive prebuilt socket. It rejects the hypothesis that this technique alone yields one physical socket or arbitrary-message reception.**

G-024 should separate **two architectures**: (A) a genuine physical contact port with no controller-selected graph endpoint, and (B) an explicitly defined *logical* boundary whose carrier agents may be replaced solely by native rewrites. A successful claim must accept mixed gamma/delta words, preserve causally distinguishable outputs, and demonstrate that the next inlet is recreated or exposed by the substrate without an external graph-walking gate selector. Preserve the six native laws and include no-input, wrong-type, and reuse controls.
