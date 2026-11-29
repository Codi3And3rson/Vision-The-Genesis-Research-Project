# GENESIS — G-011: Sequential input response and repeated-disturbance tests

**Date:** 2026-11-22  
**Status:** Executed in the assistant research environment, reported with holdout tests, hash-chained event replay, and full deterministic recomputation.  
**Conclusion:** The augmented Genesis contact universe supports **short-lived, repeated, resource-triggered changes in a non-destructive local observable**, but this experiment does **not** demonstrate autonomously reusable function, self-maintenance, material-dependent regenerative repair, metabolism, life, or reproduction.

## Scientific motivation

G-010 recovered a three-symbol input/output truth table after inserting resource material into a spatial gap. Its readout was **destructive**: each input was independently injected into a *copy* and observed to see whether an output node disappeared. This is a valid single-use truth table, not proof of one structure handling multiple inputs in sequence. G-011 corrects that limitation by following **one persistent world through successive input rounds** and inspecting its output without destroying or rewinding that world.

The unchanged original computational physics remain three symbols (`gamma`, `delta`, `epsilon`) and six interaction rules. G-010's experimental three-site adjacency-contact physics remains external to that kernel; supplies and disturbances are **experimenter-triggered**, not autonomous acts of an inhabitant.

## Operational definitions

- **Readout:** a passive, port-aware two-hop observation rooted at the existing output anchor `(8,2)`. The observation records node symbol types, local port connectivity, and distance to their adjacent endpoints. It excludes node IDs, full-world graph size, random contact tags, and process history. It is an imperfect *structural observable*, **not** a demonstrated high-level semantic function.
- **Sequential trial:** at each round, fork the current state into `gamma`, `delta`, no-material, and no-contact *controls*. The gamma treatment alone becomes the next live state. The live path is **not reset** to the original seed between rounds. Branching is solely an experimental counterfactual.
- **Causal round:** both gamma and delta treatments leave the output anchor intact; their local output observations differ; gamma differs from both controls; and **both** inputs undergo at least one native resource-derived rewrite within two graph hops of the output. This last condition reduces, but does not eliminate, passive resource-echo false positives.
- **Repeated response:** two (possibly nonadjacent) causal rounds out of three. **Consecutive response:** two adjacent causal rounds. **Three-round response:** all three qualify.
- **Damage test:** remove a surviving *non-interface* node from a candidate with a functional causal distinction at a checkpoint, confirm the function is lost, then try ordinary contact and supply of gamma/delta/epsilon. A qualified recovery must pass the same functional test, fail both sham and no-contact controls, and involve a material-derived native rewrite near the output. No repair operator is supplied.

All statements are limited to the 3-round trial horizon and controlled experiment settings. The observations do not prove a general law of impossibility or indefinite behavior.

## Experiment 1 — Initial exploratory screen

The coarse screen ran 512 treatments (four starting damage types × 128 port-mark seeds). It required an intact output and activity in later rounds but did not demand a resource-derived local rewrite. Only two candidates satisfied its loose definition. Subsequent causal checks show why this criterion is insufficient: local differences can reflect passive symbol proximity and externally supplied contacts rather than persistent computation. The coarse report remains in the package as diagnostic evidence, not a primary success metric.

## Experiment 2 — Strict causal screen and unused-seed holdout

| Measurement | Exploration (port seeds 0–255) | Holdout (256–511) | Combined |
|---|---:|---:|---:|
| Paired three-round trials | 1,024 | 1,024 | **2,048** |
| At least one causal round | 107 | 88 | **195** |
| At least two causal rounds (not necessarily adjacent) | 6 | 3 | **9** |
| Two consecutive causal rounds | 3 | 2 | **5** |
| All three causal rounds | **0** | **0** | **0** |

One reproducible two-consecutive-round witness is **damage=1, port-mark seed=1**. Both independent gamma and delta treatments alter the local output descriptor and execute near-output resource-derived rewrites in rounds 1 and 2; round 3 fails the stringent condition. The anchor remains present. The worlds are not autonomous: the test harness supplies the input resources and invokes encounters.

After each round in this witness, the gamma treatment has **zero remaining active native rewrite pairs**. Further native computation therefore requires another externally arranged resource/contact opportunity. The readout is non-destructive, but a continuing, self-powered transducer has **not** emerged.

The two searches reused the *same starting functional graph and damage-type family*. The holdout varied the seeded physical contact microstate, not the underlying architecture or physical rules. Consequently, 2,048 trials are **not** 2,048 independent kinds of inhabitants or an unbiased sample of all possible worlds.

## Experiment 3 — Repeated material-loss challenge

Nine candidates that passed at least two rounds were examined at checkpoints one and two. For each qualifying checkpoint, individual non-interface graph nodes were removed. The test required that the removal actually abolish the pre-damage causal function, then examined new gamma, delta, and epsilon supplies in paired control worlds.

| Metric | Result |
|---|---:|
| Candidate contact conditions challenged | 9 |
| Injured functional trials | **66** |
| Apparent post-injury functional return | 4 |
| Qualified material-dependent functional recoveries | **0** |

The four apparent recoveries fail stronger controls: two have **no resource-derived native rewrite near the output**; two also recover under the no-contact control. None qualifies as demonstrated regeneration or autonomous repair.

**This negative result is important:** structural reconnection and one or two rounds of functional signaling are not equivalent to rebuilding a lost capability.

## Integrity and reproducibility

- The founding `genesis_kernel.py` and its six original rules are unmodified (SHA-256 `67ae1afcbac32ca8d6422c95c331dfda5bba367cda8d6d4cfd2b85b9cec1ace2`). The G-009 contact-controller source `genesis_invariant.py` is also unmodified (SHA-256 `8fc5809aa6c167173ba3894eb03e88be15cd07ad07e72b06fc81c53b1b72c160`).
- Four independent event-chain archives are included for sequential gamma, delta, no-material, and no-contact witnesses. Every supply, encounter, and native rewrite is replayed, with round checkpoint state hashes.
- **64/64** bookkeeping node-ID relabel tests preserve the physical marked witness and observed sequential gamma responses. This does not imply independence from different random physical marks.
- The full suite contains **143 passing tests** (125 inherited and 18 G-011 tests).
- `python g011_verify.py verify` checks source hashes, all four report digests, both 1,024-trial numerical screens, the 512-trial coarse screen, the 66 injury comparisons, 64 label checks, and the four archived worlds.

## Limitations

1. The tested graph is an externally chosen functional witness, not an emergent organism. Its damaged variants, port positions, and time horizon were chosen by the experimenter.
2. Contact and supply are **additional experimental world laws/operations**, not the original six combinator interactions. The original kernel by itself has no independent-component encounter rule.
3. The readout is a local structural descriptor, not a robust abstract computational task. Even near-output mixed rewriting cannot by itself establish purposeful processing or a generalized function.
4. Input supply and contact opportunities are imposed externally at every round. A spontaneous resource economy, growth mechanism, or maintenance policy has not been demonstrated.
5. Trial classification is finite and sensitive to the chosen two-hop radius, selected input symbols, output anchor and the physics microstate. Zero 3-round witnesses does not prove that none exists.
6. The original kernel charges finite fuel for every rewrite; no completely closed finite-fuel world can perform infinitely many paid rewrites. Dormancy is different from death, but ongoing **activity** requires an energy/resource flow.
7. Node removal is an experimental intervention. No tested structure identifies injuries or intentionally reconstructs missing material.
8. We have not demonstrated self-reproduction, heritability, adaptation, or evolution of model weights.

## Next falsifiable experiment — G-012: Autonomous resource ecology

Replace externally timed `supply` pulses with a **separate, general, spatial reservoir and unbiased diffusion/encounter law**, plus explicit material/energy accounting. Inhabitants (if any emerge) do not receive a repair instruction; they can only exploit the same low-level physics as every other structure. Compare against no-flux, no-contact, shuffled-input, and simple inert-graph controls.

A meaningful G-012 result would require a bounded structure to remain functional across many independently scheduled interactions, draw a measurable resource flux from its surroundings, preserve organization, and survive repeated nontrivial damage better than controls. The experiment should *not* favor a particular final shape or predefine a biological organism.

**Bottom line:** G-011 shows finite, locally causal, repeated input sensitivity in the experimental contact universe, but no complete three-round witness and no qualified repair after fresh injury. This is a measurable constraint and a better test, not yet a discovery of life.
