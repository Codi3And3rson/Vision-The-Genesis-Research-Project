# Genesis Seed 0.43 — G-043: Multi-Contact Boundaries, Native Splices, and the False Service Loop

## Abstract

G-043 tested whether the unchanged six-rule Genesis interaction-combinator kernel can sustain a **stable, natively operated two-symbol input service** at a **fixed pair of physical ports**, rather than having the host calculate and contact a different agent after every message as in G-042.

**Positive but one-shot:** A packet attached at **two auxiliary ports** can undergo native computation that *joins the two existing seed ports to one another*. The original seed agents survive, and the connection is made by a genuine original `Universe.rewrite` rather than by host rewiring. The fixed ports then become occupied and cannot accept the next fixed-format message. This demonstrates limited **native boundary topology writing** by a two-wire packet, not renewal. The pulse computation begins inside a packet that was already active **before** contact; it does not demonstrate native activation by the contact itself.

**Negative within the registered family:** An exhaustive enumeration of **2,784 fixed packet designs** (928 designs each in three interface geometries) found **zero** two-symbol, repeatably usable fixed-port services. For both auxiliary/auxiliary geometries, seed agents remained intact in all valid trials. For auxiliary/principal designs, original gate destruction occurred in every one of the 1,800 valid individual runs. A separate **connected, preactivated internal clock** ran with and without either input but produced the **same native internal readout**; preexisting activity alone is not evidence of input processing.

The result **does not rule out** nonquiescent interactive circuits, dynamically defined logical ports, time-staggered multi-contact protocols, or other unrestricted interaction-net architectures. Host packet manufacture and attachment remain experimental operations. No autonomous router, unlimited memory, renewable communication, intelligence, or life is claimed.

## Preserved substrate

- `genesis_kernel.py` is unchanged (SHA-256 `67ae1afcbac32ca8d6422c95c331dfda5bba367cda8d6d4cfd2b85b9cec1ace2`).
- The original agent symbols remain `gamma` (arity 2), `delta` (arity 2), and `epsilon` (arity 0).
- Only the six original native rewrite rules act on the net after contact: gamma–gamma, delta–delta, gamma–delta, gamma–epsilon, delta–epsilon, epsilon–epsilon.
- All initial seed construction, packet construction, and both physical contacts are **host** operations. The host does not perform rewiring, renaming, topology search for a new input address, or disconnecting at any later stage.
- Replayable event logs record exact native active pairs, native rule, and SHA-256 hash after every rewrite.

## Experiment definition

A quiescent three-agent connected seed is assembled with two declared, initially free physical ports. Each packet has a variable gamma/delta message agent and exactly two fixed gamma/delta helpers. The **same labeled internal packet geometry** must be used for both message values. The two specified free contacts are connected once; all subsequent mutations must be native. Packet-local active pairs **before contact are allowed but marked**.

There are seven noncontact packet ports and **232 labeled partial matchings**. Each geometry has four fixed helper-symbol pairs, yielding `232 × 4 = 928` packet designs, each run independently on gamma and delta. The three geometries are:

1. **Two auxiliary ports on the same surviving root**, with payload auxiliary ports attached to both root auxiliaries.
2. **Two auxiliary ports on distinct surviving seed agents**, attached to the same payload auxiliaries.
3. **One auxiliary and one principal seed port**, with payload auxiliary attached to the root auxiliary and payload principal attached to a different seed agent's principal port.

Each native run is drained to quiescence with a 40-step bound. Designs causing invalid topology or exhausting that bound are marked invalid. The full search is exhaustive **only for these packet sizes, symbols, geometries, matchings, and chosen seeds**.

## Exhaustive search results

| Measurement | Same-root auxiliary pair | Distinct-agent auxiliary pair | Auxiliary + principal |
|---|---:|---:|---:|
| Two-symbol designs examined | 928 | 928 | 928 |
| Designs valid on both symbols | 900 | 900 | 900 |
| Invalid / nonquiescent designs | 28 | 28 | 28 |
| Valid individual symbol trials | 1,800 | 1,800 | 1,800 |
| Trials containing any native rewrite | 568 | 568 | 1,800 |
| Trials preactivated before contact | 568 | 568 | 152 |
| Trials where contact produced the **first** active pair | 0 | 0 | 1,648 |
| Trials natively splicing the fixed auxiliary ports | **36** | **36** | 0 |
| Valid trials consuming an original seed agent | 0 | 0 | **1,800** |
| Trials with both fixed ports free after computation | 32 | 32 | 0 |
| Designs achieving full, repeatable two-symbol fixed-port decoding | **0** | **0** | **0** |

The 32 single-symbol auxiliary trials with both ports free occur in designs that do **not** release the interface under both symbols; those trials leave no changed, reusable seed interior. In 36 individual trials per auxiliary geometry, the two fixed ports became connected to one another natively, preserving a topological record but **occupying the interface**.

### Direct contact must not be mistaken for native decoding

In the same-root auxiliary protocol, **884 of 900 valid designs** had different terminal root-port observations between gamma and delta. That statistic **does not imply native decoding**: the host directly attaches different gamma/delta packet agents to the observed auxiliary port. In all **1,800** valid individual same-root trials, that observed port changed immediately upon host attachment, before any native rewrite. Only **568** of those trials performed any native rewrite; the rewrites in this auxiliary-only family were already enabled *inside the packet prior to host attachment*. A change in the observed `symbol` field alone is therefore not an adequate causal test.

The more stringent diagnostic compares (a) before contact, (b) immediately after the host's two connections and **before rewriting**, and (c) after native rewriting. **432** same-root auxiliary trials changed the observed port state between (b) and (c); these changes include native splicing and other packet-side transformations, but none yields a **reusable** fixed-port service.

## Exact fixed-auxiliary boundary lemma (quiescent start)

**Claim.** Let `S` be an initially quiescent finite interaction net with a fixed set `A` of initially free auxiliary ports on existing seed agents. External packets make connections **only at ports in `A`**. Subsequently only original native interaction rules execute. Then:

1. No original seed agent is consumed by a native rewrite.
2. Every original seed-to-seed edge present before contact remains present.
3. Native packet rewrites can form new connections between ports in `A` without consuming original seed agents.
4. **If all contacted ports in `A` are free at the terminal quiescent state**, the original seed's entire internal graph on original agents is unchanged. Thus this protocol cannot both return all fixed auxiliary docks to their original free condition **and** leave an intrinsically altered original seed as persistent memory.

**Argument.** A seed agent can be consumed only at a principal–principal active pair. Before contact `S` has none. The external connections touch only free seed auxiliaries; hence they do not form an active pair with a seed principal. Inductively, packet-only native interactions cannot consume any original seed agent: its principal port remains either free or at the same nonprincipal original-seed connection. Every original seed-to-seed edge therefore remains unchanged. Packet interactions may rewire their *own* ports incident to attached auxiliaries, including connecting a pair of seed auxiliary boundary endpoints together. Those connections necessarily occupy the same fixed boundary ports. If all those original auxiliary ports become free again, none of the new boundary edges can remain. All original agents and edges then have their initial configuration. QED.

**Scope:** The claim does not apply to external principal contacts, an initially active seed, consuming or substituting the receiver, an interface that permits selective detachment by the host, or an independently changing internal service in an initially nonquiescent world. It is a structural statement about **the original-seed subgraph**, not a claim that packet remains or the whole universe state cannot differ.

## Principal input irreversibility under a fixed agent address

In the mixed auxiliary/principal geometry, connecting the packet principal to the free seed principal creates an active pair. Its native rewrite consumes the two incident agents. Therefore that precise original agent/port address no longer exists when the terminal state is reached. A different **native-born** principal may become available elsewhere, but using it as the next host target requires a different address protocol; it is not a second contact to the original fixed physical port.

Of the 900 two-symbol valid mixed-geometry designs, all 1,800 individual runs consumed the original marker gate. All 900 had distinct gamma/delta root-port observations, and genuine native changes at the root were observed. Those are **one-use** changes, not a persistent service. Both symbols cannot revive the original fixed principal port without violating identity or allowing host substitution.

## Fixed two-auxiliary repeated-contact control

A one-symbol control makes the difference between **port reuse** and **native memory** explicit. At the same-root two-auxiliary interface, use two gamma helpers and the fixed internal packet matching `[(0,1)]` on seven remaining ports. The gamma–gamma pair is already active *before* host attachment. Native annihilation then releases both physically fixed auxiliary ports. The exact same two host contacts can be repeated 32 times without disconnecting existing wires.

The observed results are **32 consecutive completed gamma packets, 32 native rewrites, and both fixed ports free after every pulse**. All three original agents and their original seed-to-seed edges remain unchanged. No original-seed memory transition or delta-protocol continuation is demonstrated. The archive contains full per-stage contact states, event hashes, and final states; the independent verifier replays all 32.

This is a constructive false-positive control: a repeatable interface plus positive native activity is still insufficient to establish message-dependent computation.

## Connected active clock: sham and counterfactuals

A four-agent connected seed includes a delta–delta active pair connected by an auxiliary wire to a stable observer. The observer has two free auxiliary input ports. The fixed pair of auxiliary contacts is optionally connected to a gamma or delta packet. A separate helper gamma–gamma active pair is already present in the manufactured packet.

| Intervention | Native rewrites | Original connected clock fires? | Stable root principal readout |
|---|---:|---|---|
| Sham: no packet | 1 | Yes | Gamma auxiliary 1 |
| Gamma packet, both contacts | 2 | Yes | Gamma auxiliary 1 |
| Delta packet, both contacts | 2 | Yes | Gamma auxiliary 1 |

The second rewrite in the packet arms is packet-local and exists even without contact. Although the seed is connected and computation is running, the internal observation is insensitive to which symbol was attached. This control **does not prove** that all possible nonquiescent service designs fail; it demonstrates why positive rewrite counts alone are insufficient.

## Native-splice witness and causal restrictions

An especially compact two-auxiliary example uses the same-root seed, two gamma helpers, and internal matching `[(0,1),(2,3)]` over the seven free packet ports. For a **gamma** message, a native gamma–gamma rewrite joins `(root,1)` to `(root,2)` while the root survives. The exact event and terminal edge are replayable from `g043_service_results.json`. The analogous delta message does not produce that same edge under the same geometry.

The packet was **preactivated** before contact. It is therefore a demonstration that native rewrites can write a topological boundary relation given **two externally placed wires**, not proof of input-triggered autonomous computation. After the gamma splice, neither fixed port is free, and quiescent native execution cannot disconnect them while their owner survives.

## Reproducibility and verification

From an extracted package, with Python standard library:

```bash
python -m unittest -q test_g043
python g043_verify_package.py
python g043_verify_package.py --full
python g042_verify_package.py
python g043_service.py
```

The independent verifier validates the G-043 release manifest, all inherited G-042 files, all 120 inherited founding-era Python modules, the kernel hash, and replay of the native rewrite histories of all registered witnesses, 32 repeated two-auxiliary pulses, and clock/sham controls. `--full` independently recomputes the exhaustive bounded survey.

The complete inherited and new regression suite passed **980/980 tests**: 330 early, 143 middle, and 507 recent (including 47 new G-043 tests). Early SQLite regressions emitted nonfatal resource warnings about unclosed connections. No experimental outcome is substituted for the exact original rewrite rules.

## Scientific conclusion and G-044 hypothesis

G-043 identifies a new **nonrenewable** operation—a two-wire native splice—and closes the simplest proposal that merely adding one more contact to a quiescent fixed physical dock yields repeatable autonomous communication. It also isolates a recurring false-positive mechanism: direct host attachments and preactivated packet-local computation can mimic signaling without the receiver processing the input.

**G-044 candidate:** investigate an internally supplied **moving logical inlet**, whose identity is specified by an invariant native topology (not an agent integer) and whose handoff is performed by native rewriting while an externally prepared mailbox remains attached. Evaluate with two symbols, controlled timing, no host rewiring or gate search after initialization, and input-vs-sham divergence. If the substrate representation cannot support a persistent mailbox without the host directly addressing new physical agents, document the obstruction rather than counting predetermined wiring as autonomy.
