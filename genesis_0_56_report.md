# Genesis Scientific Report — Objective G-056

**Date:** 23 November 2026  
**Objective:** Determine whether the original Genesis interaction rules can *causally* postpone relay activation until output-carrier cleanup completes, with both binary symbols and independent receiver tests. Distinguish a symbol-specific self-timed construction from a single fixed-wiring two-symbol normalizer.

## Executive finding

**Positive, exact and narrowly scoped:** G-056 constructs **two nine-agent, nine-wire, initially singly active interaction nets** (one gamma-output net and one delta-output net). Each starts with the same nine agent kinds and the same single active gamma–delta source pair. The source rewrite creates a carrier and enables exactly three independent native processing pairs. The output gamma–gamma relay pair is initially *inactive* and becomes active **only after all three prerequisite pairs are consumed**. Those events also free both auxiliaries of the selected native-born output carrier. The last rewrite attaches that clean carrier by its principal to the same fixed dock port `(7,1)`. No runtime host graph changes occur.

**Exhaustive schedule result:** The three prerequisites can rewrite in exactly `3! = 6` orders. All six have been independently enumerated in each of the two initial graphs. In every ordering the relay activates last and the same terminal state is produced. A further variant attaches a common, independently wired gamma receiver at `(7,0)` instead of the observer `(7,1)`. Its receiving interaction is enabled only after the relay connects the clean carrier; it produces distinct, persistent gamma/delta observations. These receiver variants likewise pass all six native orders. That is **24 exhaustively enumerated complete schedules**, four baseline graphs, and no runtime host graph edits.

**Unresolved:** The G and D initial **edges differ**; the output kind is selected by different input hardware, not a single variable input bit in shared wiring. Thus G-056 does **not** solve the full G-056 binary-interface acceptance test. Also, this is finite prewired computation, not autonomous construction of its own circuitry, unbounded relaying, or independent intelligence.

## Immutable mathematical substrate

The original `genesis_kernel.py` SHA-256 is:

`67ae1afcbac32ca8d6422c95c331dfda5bba367cda8d6d4cfd2b85b9cec1ace2`

Allowed computational agents are gamma, delta and epsilon. The six canonical native rules only operate on principal–principal active pairs. The host provisions initial agents and edges and selects one currently enabled pair per step, but after time zero it calls only the unchanged `Universe.rewrite` operation. Resource capacities and finite rewrite budgets are explicit.

## Symbol-specific self-arming circuits

Both circuits use the *same kind list* for agents 1–9:

`gamma, delta, delta, delta, gamma, gamma, gamma, gamma, gamma`.

- Agent 1 gamma and agent 2 delta form the sole initial active pair `(1,0)--(2,0)`.
- Agents 8 and 9 are dormant gamma relay agents. Their principals `(8,0)` and `(9,0)` have no principal–principal connection initially.
- Agent 7 gamma is the fixed observer; the output will be attached at `(7,1)`.
- The selected output is born from source commutation. Its principal reaches `(8,1)` (relay input), and `(9,2)` is attached to `(7,1)` (relay output).

### Gamma-output witness — nine edges

```text
(1,0)--(2,0)       source
(1,1)--(3,0)       delta cleaner 1
(1,2)--(4,0)       delta cleaner 2
(2,1)--(8,1)       eventual gamma output principal to relay input
(2,2)--(5,0)       byproduct gamma removal
(5,2)--(8,0)       auxiliary signal to left relay principal
(5,1)--(9,0)       auxiliary signal to right relay principal
(3,2)--(4,2)       bridge between both delta cleaners
(9,2)--(7,1)       relay output to fixed dock
```

Source commutation births two delta and two gamma agents. Two delta–delta annihilations disconnect the selected gamma's auxiliary links. The gamma–gamma byproduct annihilation routes the remaining auxiliary branches toward the relay principals. The bridge `(3,2)--(4,2)` ensures the relay principals become connected **only when both delta cleaners and byproduct removal are complete**. Then, and only then, relay gamma–gamma annihilation splices the carrier principal to the fixed dock.

### Delta-output witness — nine edges

```text
(1,0)--(2,0)       source
(2,1)--(5,0)       gamma cleaner 1
(2,2)--(6,0)       gamma cleaner 2
(1,1)--(8,1)       eventual delta output principal to relay input
(1,2)--(4,0)       byproduct delta removal
(4,1)--(8,0)       auxiliary signal to left relay principal
(4,2)--(9,0)       auxiliary signal to right relay principal
(5,1)--(6,1)       bridge between both gamma cleaners
(9,2)--(7,1)       relay output to fixed dock
```

Here the selected output is one of the source-born deltas. Two gamma–gamma annihilations free its auxiliaries. A delta–delta byproduct annihilation routes the control branches toward the relay principals. The bridge `(5,1)--(6,1)` makes relay activation contingent on completion of both gamma cleanups and byproduct removal. The same native gamma–gamma relay performs final docking.

### Native schedule proof for these two finite constructions

At step 0 the source pair is the **only** enabled pair. After that first interaction, the exact three prerequisite pairs are enabled. No other enabled pairs arise until all three are consumed. Each prerequisite annihilation preserves the availability of the others. Their six permutations exhaust all possible native rewrite orders at that stage. Native rewiring connects relay principals `(8,0)` and `(9,0)` only after the last of the three is consumed; the output carrier has two free auxiliary ports by then. The relay rewrite is therefore the unique next possible interaction. Each original dock world terminates quiescent after **five native rewrites**. The exact enumeration and immutable-kernel event hashes are saved in `g056_results.json` and independently replayed in the verifier.

## Common independent receiver

Replace the relay-to-dock edge `(9,2)--(7,1)` with `(9,2)--(7,0)`; agent 7 becomes the common gamma receiver, and two original, initially dormant readout markers are added: agent 10 gamma and agent 11 delta. Connect receiver aux `(7,1)--(10,1)` and `(7,2)--(11,1)`.

There is **exactly one original wire** from the sender+relay subsystem to the receiver+markers subsystem. Both receiver variants have the **same receiver-kind and readout wiring**. After the source, the same three native prerequisite rewrites clean the carrier and arm the output relay; rewrite 5 brings a clean native-born gamma or delta principal onto `(7,0)`. The carrier–receiver principal pair then activates and rewrites at event 5 (zero indexed), for six total native events.

| Symbol-specific sender | Clean carrier delivered | Receiver native interaction | Surviving marker `(10,1)` | Surviving marker `(11,1)` |
|---|---|---|---|---|
| G | gamma | gamma–gamma annihilation | free | free |
| D | delta | gamma–delta commutation | connected to native-born principal | connected to native-born principal |

The receiver does not read a bit by inspecting agent IDs. The physically distinguishable marker-port observations record a native causal consequence of delivery. The receiving agent is consumed and this is a **single-use receiver**, not a reusable mailbox.

This is stronger than merely docking a clean carrier: an independently constructed dormant receiver performs a further native reaction, and its marker observations depend on the delivered symbol. There are no extra sender-to-receiver wires and no host injection after initialization. The original two sender networks still have *different* initial wiring; thus the experiment does not demonstrate context-free normalization of arbitrary upstream computations.

## Falsifiable controls and robustness

Each symbol-specific dock net has all **nine original edges** removed one at a time, in separate counterfactual initialization worlds. The receiver variants have source, output and receiver boundary wire deletions. Removing the source pair stops native execution. Removing the output-to-relay wire destroys correct delivery. Removing the relay-to-receiver/dock wire stops delivery. These operations are **not performed during runtime** in the baseline worlds; they are alternative initial universes, clearly labeled in the result archive.

The baseline and all control worlds total **28 initialized worlds and 104 recorded native rewrites**. Their per-event active-pair sets, native newborn IDs, and complete state SHA-256 hashes are archived and independently replayed against the original `Universe.rewrite` implementation.

For each of two symbol-specific source topologies and each of two dock/receiver modes, additional tests use three scheduler policies with 48 deterministic relabelings/seeds: **576/576** tests retain the correct output and temporal ordering. More strongly, all 24 possible baseline schedule completions have been exhaustively enumerated. This establishes finite schedule independence for these graphs, not global confluence of arbitrary Genesis nets.

## Bounded fixed-topology two-symbol search — negative result

The supplemental `g056_screen.py` explores local edits of **both** new self-timed motifs. Each candidate keeps an initially active gamma–delta source pair, the nine-agent layout, and a fixed `(7,1)` dock. It applies zero or one swap of two endpoints from distinct non-source edges (the source edge never changes), selects exactly one helper agent from 3,4,5,6 as the gamma/delta variable input, and varies the remaining three helper kinds. The identical candidate wires are used in the gamma and delta input worlds.

`2 base motifs × [1 + C(8,2) × 2 swaps] × 4 variable helper choices × 2³ other helper choices = 3,648 designs`.

Each input world is run under the minimum active-pair schedule with 65-native-rewrite and 130-agent limits. Designs that do not terminate within those limits, lack the required initially singly active source, or raise resource/invalid-topology errors are marked invalid rather than counted as evidence of success or failure.

| Restricted search metric | Designs |
|---|---:|
| Total candidate designs | 3,648 |
| Valid for both input values | 1,717 |
| Invalid or out of bounds | 1,931 |
| Native-born gamma for G and delta for D at shared principal dock | 28 |
| Those with even one auxiliary-clean output | **0** |
| Those with both outputs auxiliary-clean | **0** |

**This is neither an exhaustive survey of all nine-agent graphs nor a proof of binary normalization impossibility.** The search varies only one helper's kind, within one local edge-swap neighborhood of two hand-built motifs, with a particular observer, bounded runtime, and deterministic scheduling. Larger nets, alternative encodings, and other causal barrier topologies remain open.

## Reproducibility and integrity

`g056_selftimed.py`, `g056_screen.py`, `test_g056.py` and `g056_verify_package.py` are new files. The SHA-256 file manifest checks all new and inherited files (excluding the manifest itself), confirms all 637 files from G-055 are unchanged, and verifies all 120 founding Python modules. Native event replay independently verifies every archived interaction and its state hash; `--full` independently reconstructs the experiments and bounded search. No founding kernel modifications or hidden runtime host graph operations were made.

## Next research objective — G-057

**Can a single variable-input native circuit use a causally armed control bridge to normalize both gamma and delta?** The precise goal remains one fixed initial wiring, variation of an input *symbol only*, production of a native-born two-auxiliary-clean binary carrier, and successful native delivery to the same independently constructed receiver under **all** enabled-pair schedules. G-056 supplies a certified synchronization primitive for each symbol but has not yet combined them into one modular interface.
