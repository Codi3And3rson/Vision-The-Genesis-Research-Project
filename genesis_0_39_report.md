# Genesis Seed 0.39 — G-039: Pre-lock Third-Gate Arming and Three-Message Terminal Discrimination

## Abstract

**Constructive result.** The unmodified Genesis interaction-combinator kernel admits a finite, preconstructed circuit in which an initially **protected third-message gate is freed by native rewrites during the first message**, stays free through all four two-message histories, and accepts a fixed-geometry third packet. Each of the eight gamma/delta three-message words changes a receiver port through **three native rewrite steps** after third contact. The same two receiver auxiliary-port observations produce **eight distinct terminal codes**. None of the four second-message codes is lost when the third packet is processed.

**Important qualification.** This result **does not** complete the stronger G-039 hypothesis stated in G-038. The gate becomes available **after message one**, not specifically as a consequence of message two; the second message still leaves a principal-lock on receiver port 2 in GD and DG. The third message is decoded at a *different* receiver port, and four of eight resulting port-1 observations are themselves principal-locked. The circuit is finite and terminal, not a rearming autonomous three-message receiver or a fourth-message channel.

All circuit construction, first payload symbol preparation, first contact, second packet manufacture and attachment, and third packet manufacture and attachment are **host interventions**. Only the original `genesis_kernel.Universe.rewrite` performs computation. No founding law was modified.

## Protocol and explicit preconstructed geometry

Build the original G-037 two-relay decoder with its already declared idealized shared second-input dock. Before either input, add one new `gamma` agent **T = 19** to the original circuit:

| Initial physical connection | Purpose |
|---|---|
| `T.principal(0) — head(12).auxiliary(1)` | Protect third contact until first-message native consumption of the head |
| `T.auxiliary(1) — anchor(4).principal(0)` | Retain the originally free anchor principal as a third-input computation path |
| `T.auxiliary(2)` unconnected | Spare port; no extra functionality assumed |

The original receiver is agent 1, a `delta` with independently observed auxiliary ports **1** and **2**. Before first contact there is **no active principal–principal pair**. The bridge's principal is not free, so the experimenter cannot use it for the third contact.

**First message:** the host sets the existing input payload agent's symbol to gamma or delta, attaches the original carrier, and lets native rewrites drain. The bridge's edge to head(12) disappears through consumption of the head. In both first-input histories, **T.principal becomes free by native computation**. The original first-input selection of primary versus alternate second gate is preserved.

**Second message:** the host constructs and contacts the unchanged G-037 fixed three-agent packet at the *sole selected* available primary/alternate successor gate. The selection still relies on the G-036/G-037 **idealized shared spatial dock** and an external contact procedure; this experiment does not solve physical port convergence. Native rewrites yield the same four port-2 terminal observations as G-037. T stays intact and its principal remains free.

**Third message:** the host builds a two-agent packet consisting of the variable third input agent (`gamma` or `delta`) and one fixed `gamma` helper. Their only internal edge is **message.auxiliary(2) — helper.principal(0)**. The host joins the *same predeclared* `message.principal(0) — T.principal(0)` for all eight words. There is no active pair inside the packet before the contact and no host change to the receiver ports. Exactly three native rewrites then change receiver auxiliary port 1; port 2 stays unchanged.

The circuit never performs its own packet construction, contact, sensing, or scheduling. Host contacts are explicitly distinguished from the native causal computation that follows.

## Complete three-message terminal truth table

`G` = gamma; `D` = delta. Each readout is the symbol and port index of the physical endpoint connected to the **surviving original receiver**. Each row ends quiescent. The paired observation is `(receiver.port2, receiver.port1)`.

| Word | Receiver port 2 | Receiver port 1 | Third-induced port-1 change | Third native rewrites |
|---|---|---|---|---:|
| GGG | gamma auxiliary 2 | gamma principal 0 | Yes | 3 |
| GGD | gamma auxiliary 2 | gamma auxiliary 1 | Yes | 3 |
| GDG | delta principal 0 | gamma principal 0 | Yes | 3 |
| GDD | delta principal 0 | gamma auxiliary 1 | Yes | 3 |
| DGG | gamma principal 0 | gamma principal 0 | Yes | 3 |
| DGD | gamma principal 0 | gamma auxiliary 1 | Yes | 3 |
| DDG | gamma auxiliary 1 | gamma principal 0 | Yes | 3 |
| DDD | gamma auxiliary 1 | gamma auxiliary 1 | Yes | 3 |

Exactly **8/8** paired terminal observations are distinct. Second-bit native changes of receiver port 2 occur in **4/4** histories. Third-bit native changes of receiver port 1 occur in **8/8** histories; all 8 preserve their earlier port-2 token. All receivers survive; all eight terminal graphs are quiescent. **4/8** final port-1 tokens are mutable auxiliaries, and **4/8** are absorbing principals. In particular, the GD and DG **port-2 principal locks remain untouched**, as required by the G-038 lemma.

The information is distributed over two receiver ports, not serially rewritten into one continuously mutable register. The experiment demonstrates terminal three-bit discrimination, not a functioning independent computational inhabitant.

## Causal controls (each input word independently reconstructed)

| Control | Tested words | Native rewrites after third-packet manufacture/contact | Receiver unchanged |
|---|---:|---:|---:|
| Sham, packet manufactured but not attached | 8 | 0 | 8/8 |
| Packet attached to a **separate delta decoy** constructed before first input | 8 | 12 aggregate | 8/8 |
| Protected-port counterfactual, bridge attached initially to static `(9,1)` instead of consumed head `(12,1)` | 4 two-message words | Not applied; contact is unavailable | Third principal stays protected in 4/4 |

The decoy demonstrates that native third-stage activity alone is insufficient to change the receiver: the prebuilt signal path matters. The static-blocker experiment is a **different initial world**, not illicit after-the-fact rewiring.

## Finite search results

### Initial bridge survey

Every member of a **196-design family** was evaluated: the bridge's principal initially connects to one of seven free auxiliary endpoints, its designated receiver-side auxiliary is 1 or 2, its symbol is gamma or delta, and the spare auxiliary is either empty or connected to one of the six other initially free auxiliaries. The anchor is always the same fixed `(4,0)` endpoint.

| Predicate | Designs |
|---|---:|
| Enumerated initial designs | 196 |
| Valid through both first inputs | 100 |
| Valid through all four second histories | 80 |
| Predeclared third gate free after all four second histories | 32 |
| Of those, already free after **both first inputs** | **32** |
| Third gate free and all four second readouts distinct | 32 |

In this restricted family **no complete four-word release occurred exclusively during the second message**. This is a finite search observation, not a theorem about all circuits or larger bridges.

### Third-packet geometry survey on the chosen bridge

Each third packet is manufactured by the host with fixed internal geometry across its gamma/delta variable input. Helpers are fixed gamma/delta. Each candidate is evaluated on eight independent three-message histories. Only native rewrite rules compute after the contact.

| Metric | 2-agent packets | 3-agent packets |
|---|---:|---:|
| Candidate dormant layouts checked | 52 | 2,752 |
| Valid, quiescent eight-word outcomes | 48 | 2,408 |
| Eight distinct paired codes | 47 | 2,356 |
| Eight distinct codes **and all 8 third-native port-1 changes**, without port-2 alteration | 3 | 216 |
| Maximum port-1 mutable outcomes **among those causal eight-code designs** | 4/8 | 4/8 |

The 3-agent family excludes 304 helper-principal layouts that would compute **before contact**. In the restricted packet families, no fully causal eight-code design left all eight port-1 observations mutable. Some valid layouts left all eight mutable but **failed the native-change criterion**, so such cases are not successful renewable third-message decoders.

### Scheduler and graph-ID robustness

**58/58** paired conditions passed all critical checks: `min` and `max` native pair selection, **24 seeded random scheduling cases**, and **32 independently relabeled-agent-ID conditions**. These are deterministic recomputations, not proofs against all possible schedules or larger worlds.

## Reproduction and provenance

The released source stores all eight complete native event histories and stage-boundary state snapshots. Each native transition is independently replayable by calling only `Universe.rewrite` on the recorded active pair; the resulting canonical state hashes and full final states are compared. A separate package manifest SHA-256-checks the release contents. All **120 G-037-inherited Python source files** and the founding kernel remain hash-identical to their pinned versions. Baseline G-038 verification and regression tests are preserved. The full inherited regression split was executed: **330/330** early tests, **143/143** middle tests, and **347/347** recent tests (including G-039), for **820/820 passing**. The early group reported non-fatal inherited SQLite `ResourceWarning` messages.

```bash
python -m unittest -q test_g039
python g039_verify_package.py
python g039_verify_package.py --full
python g038_verify_package.py
python -m unittest -q test_g038
```

To regenerate the new results from source, run `python g039_diversion.py`. It uses the standard Python library and inherited Genesis modules.

## Conclusion, boundary and G-040 hypothesis

**Established:** a native first-message event can release a **genuinely protected, predeclared third gate** without changing kernel laws, and later third input can cause distinct native changes for all eight three-message histories while preserving a separately encoded two-message state.

**Not established:** post-second-only gate release, four-word pre-lock normalization to an all-mutable receiver port, a non-idealized single physical dock for the second message, native packet manufacture/contact, a fourth-message gate, a reusable multi-input protocol, life, intelligence, or autonomous self-maintenance.

**Next falsifiable G-040 objective:** construct a *single fixed physical external second-input interface* and a gate whose principal is **still protected after either first input** but **becomes free only after the second input in all four histories**. The experiment must demonstrate all eight terminal three-message observations, each native causal transition, no host internal rewiring or word-dependent internal gate selection, and assess whether a further fourth contact is genuinely enabled. No claim of continual communication should be made until a single circuit passes an actual next-input test after each completed prefix.
