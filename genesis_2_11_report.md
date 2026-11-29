# Genesis G-211 — Gate Renewal and Early Input Activity

**Partial positive: the complete core/helper/gate module now has an exact native return, including the gate's three external connections. Strict input protection still fails.** A legal eleven-event cycle restores all three roles and all five labelled module cuts using identical six-delta packets, one initial gate, and no external rewiring. But the next packet's gate-copy entry can become enabled after a single rewrite, before helper or gate restoration is complete.

This separates two questions that a core-only check would conflate: can the gate reconstruct its actual wiring, and does it prevent every entry into the next input until restoration is complete? The first has a finite native witness. The second has a native counterexample.

## Complete gate-copy candidate

The module contains gamma loops `C,H` and a gamma gate `A` whose three ports are separate external connections. Every packet contains six delta agents `D,T,B,R,S,U`, with four internal wires:

```text
D.2 — T.0       T.1 — B.0
R.1 — B.1       S.1 — T.2
```

The same five incoming and outgoing roles are used for each packet:

| Module role | Packet incoming port | Packet outgoing port |
| --- | --- | --- |
| Core principal | D.0 | U.1 |
| Helper principal | D.1 | B.2 |
| Gate principal | R.0 | R.2 |
| Gate auxiliary 1 | S.0 | S.2 |
| Gate auxiliary 2 | U.0 | U.2 |

Each outgoing port connects to the corresponding incoming port of the next packet. Final outputs meet passive anchors. Packet species, internal indexed wiring, and all ten boundary labels match exactly. Each packet has two connected components; both belong to the declared input. There are only three functional gamma agents initially, independent of packet count. No packet contains a prepared gamma helper or gate.

Gate copying uses the unchanged interaction rules directly. `A` meets `R` at their principals; the resulting two deltas annihilate with `S` and `U`. Either order of those two auxiliary-copy interactions produces two native gamma gates with the correct three-port wiring. One copy serves the current release, while the other occupies all three gate roles at the next packet. This is an exact gate copy, not a gamma loop offered as a substitute.

## Whole-module return and the counterexample

One legal eleven-event ordering consumes the first packet and the original module and restores native core/helper/gate IDs `(32,36,28)` at the second packet. The inherited exact matcher checks all five labelled cuts. The live-agent partition contains only this reconstructed module, the untouched second packet, and five passive anchors.

Its ledger is `20 initial + 16 born - 22 consumed = 14 final`: three renewed gamma roles, six future delta agents, and five anchors. The main core header first becomes enabled at event eleven in this ordering. Nevertheless, its gate-copy entry was already enabled at events three through ten. The chosen ordering deliberately postpones that enabled interaction; the evidence retains those violations.

An even shorter counterexample chooses the initial gate-copy interaction first:

```text
rewrite (3,7)     # original gate A with first packet R
enabled (13,24)   # second packet R with a newborn gamma
```

After this one event, the next packet's `R` can interact while the original core and helper have not yet operated. The newborn gate's auxiliary connections still run through the commutation square. Neither its complete gate template nor the whole next module matches.

**Every principal interaction involving the next packet counts as input activity here.** This includes its gate-copy entry, not only its main `D` header. Counting only the main header would hide consumption of part of the next identical packet before the required boundary exists. A weaker protocol allowing such preprocessing would be a different contract; this probe does not establish its safety over all schedules.

## Gate and replacement controls

A separate four-delta construction establishes that a native gate can delay core/helper release. It places one three-port gamma gate between the generated core and the next header. An extra copying branch sends a newborn gamma to the intended next gate-principal boundary.

All **378 first-release paths** have ready core/helper loops and a newborn replacement gamma. In 336 paths all retiring material is gone; 42 still have old-helper/sibling cleanup pending. The replacement gamma has its auxiliary ports joined to each other, so none reconstructs the three-port gate. Correct species and principal placement do not supply the missing routing connections.

Blocking the gate's signal connection in a separately prepared graph gives **112 terminal paths and zero releases**. This confirms that this gate is a release dependency, unlike G-210's disposal helper. Changing the gate to delta instead yields a five-event premature-release counterexample.

The four-delta construction is a one-handoff control, not a recurrent complete interface: the future core-continuation edge is passively terminated, and the replacement branch does not reconstruct a gate there. The six-delta candidate above explicitly provides a repeated five-port interface and correct native gate copies, resolving that particular wiring limitation while exposing the early-entry failure.

## Scope and next requirement

The retained results are:

| Question | Evidence | Outcome |
| --- | --- | --- |
| Can all three gate ports be copied natively? | Both three-event local copy orders | Yes. |
| Can the entire module return at the next identical packet? | One eleven-event native witness | Yes, under the chosen ordering. |
| Does the regenerated gate protect every input entry? | One-event legal counterexample | No for this candidate. |
| Can a native gate delay the core/helper header? | 378 first-release paths and blocked-gate control | Yes for the separate four-delta construction. |

The next design must prevent the next packet's `R.0` from becoming active until the new gate's auxiliary-copy operations and helper restoration are complete. That blocking mechanism must itself belong to the renewed module. No general impossibility claim follows from these candidates.

Verification remains bounded. The four-delta scans stop at first release or quiescence within twelve events and 4,096 explored prefixes; no bound is reached. Only one representative per outcome is retained. The six-delta case uses two local copy witnesses, one exact return, and one counterexample; its full schedule space is not enumerated. **51 native event records** are retained in total, including repeated prefixes, not 51 independent trials.

Eleven focused tests plus eleven existing kernel/archive tests pass. Evidence regenerates byte-for-byte, the founding kernel remains unchanged, and recorded inherited artifact hashes match. See `g211_validation.json`, `g211_tests.txt`, and `README_G211.md`. The implementation reuses the existing interface matcher and native-event helper; no general audit framework or broad topology search was added.
