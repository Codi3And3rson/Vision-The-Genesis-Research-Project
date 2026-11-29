# GENESIS G-015 — Sequential Live Graph Events Without Resets

**Experiment date:** 2026-11-22  
**Status:** Executed; 1,536 screens, exact controlled event replay, counterfactual controls, node-ID invariance, and clean-package regression. Evidence of **limited live two-round transduction**, not enduring autonomous functionality.

## Scientific hypothesis

Can a single graph process externally supplied gamma/delta elements through the founding native rewrite rules, producing actual observable changes at an existing output site in two or more consecutive input rounds **without graph resets**?

This closes one measurement loophole from G-014: a potential snapshot response can be measured by simulating a **copy** of a graph, even if the original graph never processes an input. G-015 instead observes topology changes caused by native rewrites in the **actual progressing world**. Counterfactual forks are still used, but *only* to determine whether the live result was input-specific and contact-dependent.

## Experimental substrate

The selected `seed_141()` eight-agent reference has the same original gamma, delta, epsilon symbols and six rewrite rules as all previous Genesis kernels. Damage variants remove one internal node (`1`, `3`, `4`, or `5`), creating the starting worlds; this is an experimental preparation, not self-inflicted damage or autonomous behavior. Physical-port marks specify rewrite/contact priority independently of node numbering. The separate G-010 three-site contact law allows nearby free ports from different connected components to connect. It is **not** part of the founding six rules.

Every trial processes four externally presented resource types in a single continuously evolving world: **gamma, delta, gamma, delta**. Each input round permits five encounter steps and at most eight original rewrites following each encounter. The world is not reset, and previously generated nodes and edges carry forward across all four rounds. The monitor is fixed at the transported output anchor (original port `(8,2)`).

The **external observer** records a live output event only when an original native rewrite visibly changes the *port-aware, two-hop rooted neighborhood of that anchor* at that precise rewrite. A supply or contact action alone cannot emit an event. All such events, including input-independent endogenous changes, are recorded in every treatment and control. Separately, a lineage tracker identifies whether an event involved resource-derived material actually participating in a native rewrite. The observer itself does not alter the graph, and events are not programmed into its physics.

**Per-round acceptance rule:** gamma and delta counterfactual responses must each produce a resource-derived native output event; the full raw observer-event sequences must differ between input types; both must differ from the no-material and no-contact raw sequences; and both alternatives must preserve the same output anchor. The next actual live state is whichever of gamma/delta belongs to that round's fixed alternating input sequence. The counterfactual alternatives are discarded. Two consecutive passes are evidence of short-lived, repeated transduction; three/four would be stronger.

## Exploratory screens and a further confirmatory cohort

An exploratory cohort used physical seeds `0..127`. A disjoint second screen used `512..639`; this second cohort informed the development of the stricter final two-hop radius criterion and therefore **is not an untouched confirmatory holdout**. The finalized criterion was then frozen before executing a third, previously unexamined cohort using seeds `1024..1151`. Each cohort crossed four critical-damage variants (512 starting states per cohort), with four sequential live input rounds and counterfactual controls at every round. All cohorts share the **same handpicked original reference structure** and therefore do not represent 1,536 independently discovered organism types.

| Outcome | Exploration (512) | Second screen (512) | Fresh confirmatory (512) | Total (1,536) |
|---|---:|---:|---:|
| At least one qualifying live round | 75 | 78 | 70 | **223** |
| Two consecutive qualifying live rounds | 3 | 1 | 3 | **7** |
| Three consecutive qualifying live rounds | 0 | 0 | 0 | **0** |
| All four live rounds qualified | 0 | 0 | 0 | **0** |
| First-round input-specific event signature (not necessarily causal) | 166 | 185 | 168 | **519** |
| First-round fully causal signature | 31 | 37 | 31 | **99** |

Thus, two-round transduction occurred for **7/1,536 configurations (0.46%)**, but the full stringent criterion failed by the third consecutive round in every case. It would be incorrect to claim a general-purpose memory, stable computer, indefinite life, or self-maintenance from these rare results.

## Independently replayed example — internal damage 1, physical seed 1

A persistent four-round world physically receives gamma, delta, gamma, delta. Its first two input rounds satisfy the finalized causal controls. The third and fourth lack a qualifying native rewrite-derived signal.

| Real live input round | Native observer events in actual branch | Resource-derived native events | All causal criteria satisfied |
|---|---:|---:|---|
| 1 · gamma | 2 | 1 | Yes |
| 2 · delta | 1 | 1 | Yes |
| 3 · gamma | 0 | 0 | No |
| 4 · delta | 0 | 0 | No |

For the **first round**, the alternative delta branch emits 3 live neighborhood events (2 involving supplied ancestry), while the no-material and no-contact controls each emit **one native neighborhood event** (but zero involving the new input). This is critical: the raw controls are **not** artificially assigned empty output logs. They run their own native rewrite histories and can change the output. The observed event differences are evidence of an effect of input identity and contact under this specific protocol.

`g015_witness.json` and `g015_world.sqlite` independently replay and verify four worlds (live sequence, alternative input, no-material, and no-contact), **53 hash-linked journal entries**, and the claimed non-reset continuation. The witness output is invariant under **64/64** checked bookkeeping relabelings; a separately selected second-screen two-round witness (`damage=1`, `seed=625`) and a fresh confirmatory witness (`damage=1`, `seed=1076`) each also passed **64/64**. The experiment's original 34 inherited Python files are byte-identical to Seed 0.14, including the founding kernel SHA-256 `67ae1afc...b19bcec1ace2`.

## Boundary of the discovery

G-015 provides a stronger operational measurement than snapshot-only assays: *some genuinely executed resource-influenced native rewrites produce distinct, observable changes in consecutive rounds of one world.* This is **not** yet an independent programmable interface, an encoded output bit, a graph-produced signal packet, indefinite function, autonomous resource supply, homeostasis, intelligence, biology, or self-repair.

The output is observed by a **passive external monitor** of the output site's radius-two structure. It is not emitted by an inhabitant into a communication channel, and the input pulses remain scheduled by the researcher. These qualifications prevent overclaiming even when signal differences are reproducible. The run horizons and selected reference are limited; zero three-round examples in this sample does not establish an impossibility theorem.

## G-016 question

Can we find an intrinsic, reusable **port-level communication interface** where the graph itself transports a recognizable signal or token into a distinct output channel, with no externally inferred two-hop topology signature, and can that transduction repeat across three or more inputs without resetting or adding repair-specific physics? Such a finding would distinguish genuine reusable local communication from externally classified changes in nearby graph topology.

## Evidence and reproduction

`g015_live.py`, `g015_archive.py`, `g015_verify.py`, `test_g015.py`, `g015_exploration.json`, `g015_holdout.json`, `g015_confirmatory.json`, `g015_world.sqlite`, `g015_witness.json`, `SOURCE_INTEGRITY_0_15.txt`, and `g015_manifest.json` constitute the primary executable record. Execute `python -m unittest -q` and `python g015_verify.py verify`. Both scripts are fully offline and require no Windows-specific dependencies.
