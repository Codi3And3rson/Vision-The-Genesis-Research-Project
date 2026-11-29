# GENESIS — G-003: Disturbance, Convergence, and the Limits of Apparent Recovery

**Status:** G-003 finite-horizon perturbation experiment completed; replay and provenance verified.

**Research goal:** Find evidence for persistence of organization after disturbances **without** introducing a life, regeneration, or repair rule. This is an inquiry into the possibility of life-supporting mathematics, **not** a demonstration of life.

## Method

- Retained the exact Seed 0.1 `genesis_kernel.py` and Seed 0.2 `genesis_explorer.py` files. Only a separate experiment harness was added.
- Selected two previously discovered finite-horizon recurrence candidates from Seed 0.2: generator seeds **247 and 261**.
- Reconstructed each original six-agent starting net, and advanced it under the original minimum-ID scheduler to two checkpoints: **ticks 16 and 32**.
- For each checkpoint, created one untouched control and separate copies receiving **exactly one experimenter intervention**: remove a graph node, change gamma to delta or vice versa, disconnect a wire, or swap endpoints of two wires. All resulting states were validated.
- Discarded graph edits which caused no change in port-labelled graph structure (up to agent ID renaming).
- For each actual perturbation, simulated its evolution for up to **96 lawful rewrites** and compared it with the unperturbed control under the same scheduler: minimum-ID, maximum-ID, and random scheduling with seeds 0 and 1.
- Characterized re-entry as at least **12 consecutive port-preserving graph-isomorphism matches** against the control's observed structural trajectory after the external intervention. This is a finite operational metric, not a universal definition of repair.
- Archived one representative control and damaged branch as separate SQLite worlds. Their initialization events contain the post-checkpoint states. The report preserves the original state and the explicit external intervention for provenance; **the experimental edit is not misrepresented as a natural world rewrite.**

## Recorded outcome

| Outcome among 484 structurally altered trials | Trials |
|---|---:|
| Returned to an observed control structural trajectory for >=12 consecutive states | **44** |
| Continued with bounded recurring structure distinct from observed control | **25** |
| Reached normal form (no active interaction) | **184** |
| Continued activity through horizon without meeting stricter criteria | **231** |
| Capacity-limited | **0** |

**28 additional proposed edits** were skipped because they did not change the port-labelled graph isomorphism class. They are excluded from the 484-trial denominator.

These 484 experiments are **correlated, not 484 independent biological trials**. They use two related selected starting nets, two snapshots, and a limited set of interventions. The outcome fractions are descriptive only and must not be generalized to arbitrary nets.

### Crucial difference by disturbance type

| Intervention | Tested | Structural trajectory re-entries |
|---|---:|---:|
| Flip gamma/delta (preserves port arity) | 64 | 26 |
| Swap two wire pairs | 164 | 18 |
| Remove a node | 128 | **0** |
| Disconnect a wire | 128 | **0** |

**Interpretation:** Certain local alterations are absorbed by the rules, restoring an earlier graph trajectory. Loss of actual components or connectivity was not shown to be repaired under the tested conditions. This does **not** prove such recovery is impossible in the substrate.

### Representative witness — exact state convergence

Candidate **247**, at tick **16**, initially has 8 agents. An experimenter flips agent **38** from delta to gamma, leaving its connections unchanged. Both the unaltered and modified systems then evolve under minimum-ID scheduling.

| Relative step after intervention | Same full world state? | Agents in each branch |
|---|---|---:|
| 0 | No | 8 |
| 1 | No | 8 |
| 2 | No | 6 |
| 3 | **Yes** | 6 |
| 4 | Yes | 8 |
| 96 | **Yes** | 8 |

Unlike merely returning to an *isomorphic* graph, in this witness **the complete represented states become identical at tick 19**, including IDs, wires, tick, fuel, and next ID. They remain identical through tick 112 under the same deterministic scheduler. Both stored branches replay and verify with the identical final state hash:

`463dd349193fe89693f9ecccedeff627c16c12d5dd003e4c04474a56ed41cb7c`

**Narrow finding:** A particular symbolic alteration can become causally irrelevant after several natural transformations. The experiment does **not** show that the system recognizes damage, expends resources to repair it, has a boundary or internal functional organization, or generates a reproducing organism. In this case the modified local component may simply be eliminated as ordinary computation proceeds.

## Verification

Bundled report: `resilience_report.json`, which includes every screened trial, its intervention description, control/damaged metrics, and a representative witness provenance. Bundled database: `resilience_world.sqlite` containing two replayable branches. `python genesis_resilience.py verify --db resilience_world.sqlite --report resilience_report.json` verifies each branch's lawful event chain, reconstructs the parent checkpoint, reapplies the declared edit, and checks archived initial and final states.

All **30** tests pass: the 18 tests inherited from Seed 0.2 plus 12 new tests covering interventions, reproducibility, sensitivity, legitimate rewrites, and tampering detection.

## Limitations and falsification

1. The external one-time intervention is **not a valid world transformation** and does not demonstrate that inhabitants can naturally perturb or heal themselves.
2. The core has no exchange with an ecological resource reservoir. `fuel` is a host-side limit, not simulated biological metabolism; `capacity` is a host-side ceiling.
3. A restored graph trajectory is **not sufficient** for self-maintenance: no functional boundary, metabolic cycle, or independent identity was defined or measured.
4. An ID-based deterministic scheduler can create artificial regularity. Random scheduling probes, but does not remove, this limitation.
5. Correlated tests, preselected starting states, a 96-step horizon, and exact graph tracking limited to <=32 agents restrict generality.
6. The experiment cannot establish indefinite survival, universal repair, spontaneous origin, or inheritance.
7. To reject the tentative hypothesis that certain single edits can be absorbed, perform new experiments on held-out nets, different checkpoints, multi-edit perturbations, and distinct schedulers. If apparent returns disappear, narrow or discard the claim.

## Next open question — G-004

**What minimal additional environmental condition, if any, allows a structure to actively restore lost functional organization after actual component removal while keeping the six combinator rules unchanged?**

The next investigation should measure protected *functions* (not only matching graph shapes), define an observable boundary, expose the structure to a shared finite resource reservoir, and apply repeated perturbations over long horizons. Compare against controls and inactive nets. The reservoir and perturbation tools must be explicit **experimental conditions**, not secretly installed repair behavior.

If the substrate cannot sustain restoration after a rigorous search, report the negative result and compare alternative minimal mathematical chemistries. Do not implement a special `repair` instruction to force success.

## Related scientific context

- Beggs et al., *Exploring the Space of Viable Configurations in a Model of Metabolism–Boundary Co-construction*, Artificial Life 2016: viability, robustness, repair under perturbation (https://pubmed.ncbi.nlm.nih.gov/26934090/).
- Taylor et al., *The MODES Toolbox: Measurements of Open-Ended Dynamics in Evolving Systems*, Artificial Life 2019: measures of evolving dynamics distinct from superficial activity (https://pubmed.ncbi.nlm.nih.gov/30933626/).
- Buliga & Kauffman, *Artificial life properties of directed interaction combinators vs. chemlambda*, 2020 preprint: alternative graph-rewrite chemistries for artificial life investigation (https://arxiv.org/abs/2005.06060).

**Conclusion:** G-003 supplies verifiable evidence of finite structural convergence after some types of disturbance. It has not discovered self-repair or life. The next scientific advance must connect this convergence to a measurable sustained *function*, especially after actual material loss.
