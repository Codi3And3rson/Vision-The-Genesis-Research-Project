# GENESIS — G-010: Material-dependent functional bridging across a spatial gap

**Date:** 2026-11-22  
**Status:** Executed, initial search + unused-seed holdout independently recomputed, and three experimental-world event histories replay verified.  
**Conclusion:** The G-007 reference input/output truth table can reappear in a component-damaged graph **only when externally supplied mathematical material forms a bridge** across a spatial separation, under the experimental G-010 adjacency-contact law. This is **not** spontaneous self-repair, missing-node regeneration, autonomous resource acquisition, or life.

## Why this experiment was necessary

G-009 found apparent resource-assisted recovery that was actually achieved by surviving pieces directly reconnecting with no external material. G-010 places the damaged source and destination at sites 0 and 2 in a three-site linear environment. The general contact rule connects free ports only from separate components at sites with distance at most one. The damaged fragments cannot directly encounter one another. Experimentally supplied gamma, delta, or epsilon structures arrive at the intermediate site 1 and can connect to neighbors without a repair-specific instruction.

The **original kernel** `genesis_kernel.py` and the six gamma/delta/epsilon rewrite rules are **unchanged**. The experimental spatial contact and resource supply mechanisms are extra physics/harness, not original native rules or autonomous actions.

## Functional definition and controls

The selected independent G-007 witness is an eight-node network from source generator seed 141. Its input is port `(2,0)`, output `(8,2)`. On independent assay copies, observing whether the output node disappears within 32 native rewrites gives the same truth table under both min-ID and max-ID assay schedules:

| Input | Original reference: output disappears? |
|---|---|
| Gamma | No |
| Delta | No |
| Epsilon | Yes |

Removing original internal nodes 1, 3, 4, or 5 eliminates this discrimination. For each candidate we compare four conditions:

1. **Treatment:** remove one necessary node, place fragments at opposite ends of a three-site line, supply new material at the middle site, permit general adjacency contacts and original rewrites.
2. **No-material sham:** the same geometry and contacts without supplying new graph material.
3. **No-contact:** the same external resource, but disable new contacts.
4. **Material ablation:** after a successful treatment, remove all surviving resource-derived nodes and retest the function. This is a separate destructive assay, not an automatic repair rule.

Each treatment has three resource pulses, five contact opportunities and up to eight native rewrites per opportunity; each final network is assayed with three distinct test symbols and two alternative scheduling orders. An additional no-new-contact continuation executes up to 12 native rewrites before reassaying. Only trials that match the original truth table, maintain an input-to-output pathway through resource-derived nodes, fail both shams, and fail resource ablation are counted as material-dependent functional bridges. Original node removal remains permanent; a different arrangement can provide the measured function.

## Results

| Measurement | Exploratory seeds 0–47 | Preserved holdout seeds 48–255 | Combined |
|---|---:|---:|---:|
| Treatment/control comparisons | 576 | 2,496 | **3,072** |
| Final assay matches original | 7 | 29 | 36 |
| Matches with necessary material pathway and valid controls | **7** | **28** | **35** |
| No-material sham functional matches | 0 | 0 | 0 |
| No-contact control functional matches | 0 | 0 | 0 |
| Material-dependent matches remaining valid after 12 extra rewrites | 7 | 28 | 35 |
| Cases with resource ancestry in the input-to-output path (regardless of function) | 287 | 1,233 | 1,520 |

**Correlated trials warning:** Each comparison includes resource symbol and contact random seed; gamma and delta can lead to equivalent physical bridges. The 35 positive comparisons correspond to **19 distinct `(damage node, random seed)` conditions**, not 35 independent discoveries. The holdout consisted of previously unused random marks, but it reused the same graph, assay, and geometry, so the results do not generalize to arbitrary structures or physical worlds.

By supplied material, 16 matches used gamma, 19 used delta, **none used epsilon**. Seven of the 35 matches included a native rewrite in which resource-derived and original material met; the other 28 were supported by **wiring** the material into the functional path rather than by reconstructing a lost component. This distinction matters: material is **structurally necessary in the tested output behavior**, but we have not demonstrated assimilation in the sense of manufacturing new functional tissue or machinery from raw resources.

### Concrete independently replayable witness

For damage to node 1, material **gamma**, random contact seed **8**:

- The intact reference distinguishes gamma/delta from epsilon.
- The damaged graph loses that distinction.
- The damaged source and output start at sites 0 and 2, so they cannot directly contact.
- Three gamma resources arrive at site 1 over three pulses.
- The treatment produces five new contact edges and connects the input/output through a material-containing path.
- The original truth table returns for **both** assay schedulers.
- Removing material-derived nodes again destroys the recovered truth table.
- The recovered truth table remains after 12 additional native rewrites without another encounter.
- **No resource-mixed native rewrite occurs in this witness**: the effect is attributable to an intermediate bridging structure formed by contact, not biochemical analogues or regenerative computation.
- Treatment, no-material sham and no-contact control have separate SQLite event histories, with valid event hash chains and matching final states. The archive includes every explicit supply, encounter and original rewrite.

## Numerical-ID independence and integrity

- **64/64** tested relabelings of the selected witness preserve its physically marked graph signature, contact count, and measured response, provided random port marks and interface anchors move with the relabeling.
- **125/125** automated tests pass (109 inherited plus 16 G-010 tests).
- Source SHA-256 for unchanged root `genesis_kernel.py`: `67ae1afcbac32ca8d6422c95c331dfda5bba367cda8d6d4cfd2b85b9cec1ace2`.
- Source SHA-256 for unchanged G-009 `genesis_invariant.py`: `8fc5809aa6c167173ba3894eb03e88be15cd07ad07e72b06fc81c53b1b72c160`.
- The screening and holdout JSON reports contain each trial result and SHA-256 integrity digests. `genesis_0_10_evidence.json` links those reports to the replayable witness SQLite archive. The `verify-all` command recomputes both sets and replays all witness events.

## What this does not establish

1. The same artificial source graph and small, externally chosen output assay are used throughout; none is an autonomously formed organism.
2. The experimenter determines the placement, resource supply, timing, and input/output measurement. No inhabitant seeks resources or intentionally maintains its function.
3. The spatial contact rule **extends** the original six-rule system. Thus the finding is for a **candidate universe with experimental contact physics**, not the unextended three-symbol kernel alone.
4. The material can bridge an input and output through new edges; the original removed node is **not regenerated**. Most witnesses have no native mixed-origin rewrite.
5. The input/output test is a destructive, one-shot output-erasure readout performed on copies. We have not demonstrated a continuously reusable function.
6. Node-ID equivariance is finite and conditional on preserving the physical port-mark microstate. Different random marks can change behavior.
7. The chosen three-site line allows established graph wires to span sites; it is a simple contact model, not a complete mechanical geometry.
8. No autonomous resource economy, self-maintenance, reproduction, hereditary evolution or intelligence was demonstrated.

## The next question — G-011: reusable functions and repeated injuries

Build a non-destructive input/output assay, with an internal state that can be queried more than once. Then test a configuration with repeated random disturbances **without external intervention targeted at repairing its function**. Introduce environmental material through a neutral supply distribution, track whether the structure acquires it and uses it to preserve function, and explicitly compare to random-graph baseline, no-material baseline, no-contact baseline, and overgrowth controls. Keep the original six laws fixed and isolate any proposed physics additions.

**Boundary of the evidence:** G-010 demonstrates material-dependent **functional bridging under experimental adjacency-contact physics**. It does not demonstrate life or self-repair as an autonomous process.
