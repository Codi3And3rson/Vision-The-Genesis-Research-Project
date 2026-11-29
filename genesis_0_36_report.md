# G-036 Research Report — Active Information-Controlled Branch Selection

**Project:** Genesis Seed 0.36  
**Scientific question:** Can one externally supplied gamma/delta bit cause an original-law native reaction to select *which of two previously protected successor gates becomes accessible*, while preserving distinct receiver observations and a mutable receiver port?  
**Verdict:** **YES for one-use binary-directed native successor selection. NO for reusable two-message decoding.**

## 1. Exact positive witness

The same dormant starting graph contains the original G-033 16 agents and two pre-attached standard agents: `selector=gamma` and `alternate=delta`. `primary=gamma` is an already-present successor. The selector's principal is linked to original cap-b auxiliary port 1, and the selector's auxiliary port 1 is linked to alternate's principal. Both successors are locked before any input, and the native graph is quiescent.

The laboratory supplies only the input symbol on an existing packet and contacts that packet's carrier to the same input head in both tests. All subsequent events use the original six `Universe.rewrite` transformations. The receiver survives in both branches, and the observed auxiliary port remains linked to another auxiliary port and therefore mutable.

| First input | Primary successor | Alternate successor | Receiver observation | Native rewrites |
|---|---|---|---|---:|
| gamma | **free** | protected | delta auxiliary port 2 | 5 |
| delta | consumed | **free** | delta auxiliary port 1 | 6 |

Exactly **one gate is free at the fixed idealized spatial dock** after either first input. The first input determines which. No externally indexed gate list is consulted at routing time, although the spatial dock itself is an idealized host-side contact mechanism. This is a finite engineered circuit, not a self-generating input interface.

## 2. Native mechanism

For gamma, a delta–delta carrier interaction releases the pre-existing primary gate. The original cap-b delta survives, keeping the selector and alternate locked. For delta, a different delta–delta interaction consumes original cap-b, joining the selector principal to the primary principal. A subsequent gamma–gamma annihilation consumes the primary gate and the selector and exposes the alternate gate via the native crossed auxiliary-port rule.

The selected successors are prebuilt standard agents. The native computation **chooses availability**, rather than creating or moving gates by external commands.

## 3. Counterfactual causality after decoding

All after-decoding controls start from the checkpoint immediately after the receiver output first changes; no external action is made in the reference branch. Cutting the active carrier principal pair prevents either gate from being released for **both** inputs. Cutting the passive receiver output edge does not change the successor choice. Severing the selector's cap-b bridge after delta decoding makes the primary gate available, instead of the alternate; this host cut does **not** directly disconnect either successor's principal port. Swapping the **active carrier's auxiliary connections** after delta decoding likewise redirects choice from alternate to primary without changing the observed output trace. These controls demonstrate that the *internal rewrite-active topology* causally mediates gate selection, while the output observer remains passive.

**Do not conflate this evidence with semantic control by the receiver's readout:** the receiver's auxiliary link is not the causal control wire. The informational distinction arises within the active graph; the observed two-case output is a readout of the branch, not its actuator.

## 4. Bounded design-family search

A fully enumerable local panel varied the new selector's connection among initially free auxiliary ports, marker type gamma/delta, marker outgoing auxiliary 1/2, and alternate gate type gamma/delta. **72** designs were examined. All 72 were dormant and valid; 64 yielded distinct, mutable paired receiver outputs, 62 yielded one available successor in both branches, and **6** selected different single successor gates depending on input.

These are six *labeled designs* (not guaranteed six non-isomorphic algorithms). The study does not exhaust arbitrary Genesis graphs or all possible encodings.

## 5. Scheduling and identity robustness

In **98 paired conditions**—64 seeded node-ID permutations, min/max ordering, and 32 randomized native rewrite schedules—both gamma and delta produced the correct one-gate choice and distinct mutable receiver readouts (**196/196 individual runs**, **98/98 paired comparisons**). No scheduler invariance is claimed outside this bounded suite. All individual native event hashes are replayable.

## 6. Two-message test and outstanding barrier

At the same idealized dock, after the first input, the host attaches a second self-looped gamma or delta packet to whichever successor's principal is **physically available**, with no input-dependent externally chosen node index. All four possible two-symbol words (GG, GD, DG, DD) were executed through the unchanged rules. All four second contacts yield native rewrites and preserve the receiver. **0/4 yield a second distinct receiver output.** The chosen gate therefore does not yet constitute a reusable binary decoding/renewal interface.

## 7. Method, reproduction and integrity

`g036_results.json` contains two complete first-contact histories, **12 intervention histories** at the earliest post-decoding checkpoint, four second-contact histories, an exhaustive 72-design panel, and the 98-condition robustness result. The verifier recreates pre-contact preparation, checks each source state and SHA-256 world hash after each original-law rewrite, and independently regenerates the full report in `--full` mode.

The founding kernel (`genesis_kernel.py`) must retain SHA-256 `67ae1afcbac32ca8d6422c95c331dfda5bba367cda8d6d4cfd2b85b9cec1ace2`. All inherited `.py` sources from G-035 are byte-for-byte preserved, not reimplemented.

**Claims not supported:** autonomous life, self-maintenance, indefinite regeneration, autonomous native packet contact, true intrinsic spatial coordinates, seven-message arbitrary decoding, or a fully reusable second-message channel.

## 8. Next objective: G-037 — Selected Successor to Decoder Coupling

Use the selected successor to initiate a second decoder stage **without external gate indexing**. Full acceptance requires four distinguishable correct two-message outcomes under GG/GD/DG/DD, with a surviving mutable receiver and a still-defined subsequent input opportunity. Control for mere gate annihilation versus genuine transmission of the second input bit.
