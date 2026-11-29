# GENESIS — G-007: Causal Resource-Specific Output Effects

**Experiment date:** 2026-11-22  
**Status:** Completed; reproduced in the primary research environment.  
**Scientific interpretation:** Controlled contact-mediated influence on a distant output, **not** life, self-repair, sustained metabolism, heredity, or restoration of G-004 functionality.

## Question

Can a primitive introduced from a separate graph component affect a distant port-level observation through the **unchanged six interaction-combinator rewrite laws**, once the separately hypothesized G-006 contact mechanism allows the components to meet?

## Physics, comparison, and controls

- **G-001 kernel remains byte-for-byte unchanged.** Three symbols: gamma, delta, epsilon. Six unmodified local rewrite rules.
- **H0 (closed):** One independent external primitive is placed beside a connected target, but no contact edge may form.
- **H1 (contact):** The same target and primitive occupy one location and may form **one** contact edge between open ports; subsequent steps execute native rewrites only, without additional encounters.
- **Output:** A predeclared free port of a different node at least three initial graph edges from the input; read out whether the original output node exists and what, if anything, is connected to its selected port.
- **Resource types:** gamma, delta, epsilon. Differences caused by this externally selected input are *operational input/output distinctions*, not behaviors chosen by organisms.
- **Scheduling:** Minimum-ID and maximum-ID native rewrite order for candidate selection; 16 additional seeded-random scheduling orders for the selected witness.
- **Selection:** Search fixed seed range `[0,500)`, eight target agents per graph, open-port probability `0.35`, at most 32 rewrites per assay. Only connected targets, a free input, and a separate free output at initial graph distance >=3 are eligible. The first free port is the input; the furthest eligible port is the output. A candidate is selected only if H1 distinguishes some inputs, H0 is resource-type-independent, both min/max policies agree, and resource ancestry reaches the observed output. Candidate ranking favors distinct outputs, preserved output nodes, larger initial distance, then earlier seed.

## Search results

| Criterion | Count |
|---|---:|
| Target initial configurations generated | 500 |
| Eligible configurations assayed | 226 |
| Distinguishing H1/H0 responses agreeing under both orderings | 6 |
| Selected target seed | **141** |
| Input | `(2, 0)` |
| Output | `(8, 2)` |
| Initial input-to-output graph distance | **5** |

The chosen witness is a **post-search selection**, not a prevalence estimate for natural emergence. The reported effects are conditionally demonstrated for this selected graph.

## Single-contact result

| External input | H0: no contact | H1: one contact | H1 native rewrites |
|---|---|---|---:|
| Gamma | Original output present | Original output present | 2 |
| Delta | Original output present | Original output present | 3 |
| Epsilon | Original output present | Original output **lost** | 7 |

The H1 contact edge is `[(2,0),(9,0)]`; the monitored port `(8,2)` is not contacted directly. For epsilon, the native rewrite trace is:

1. `gamma-epsilon` on nodes 2 and 9.
2. `gamma-gamma` on nodes 4 and 6.
3. `delta-epsilon` on nodes 5 and 11.
4. `delta-epsilon` on nodes 1 and 12.
5. `delta-epsilon` on nodes 3 and 14.
6. `delta-epsilon` on nodes 8 and 16, removing the original output node.
7. `epsilon-epsilon` on nodes 10 and 13.

A separate lineage-provenance tracker marks nodes produced from mixed target/resource interactions. The rewrite consuming the output component involves resource-derived ancestry. The tracker is part of the **observation harness**; ancestry tags do not alter the world physics.

**Scheduler check:** The resulting output profile was identical under minimum-ID, maximum-ID, and all 16 additional seeded-random rewrite schedulers on this witness. This does not prove general scheduling independence for arbitrary graphs.

## Independent spatial-placement holdout

After selecting the witness, the same target was tested in a separate experiment with **unforced** seeded lattice movement and the G-006 contact rule (**128** different placement seeds, 48 epochs, seven lattice cells, movement enabled). Unlike the single-contact protocol, the contact law remained active during these tests and could form multiple new edges.

| Holdout outcome | Observed |
|---|---:|
| Initial placements | 128 |
| Distinct resource-type outputs in H1 with H0 type-independent | **127 / 128** |
| H1 individual resource runs with at least one contact | **381 / 384** |
| Total H1 new contact edges | **628** |
| H0 contact edges | **0** |
| H1 cases where the external resource changed the output relative to H0 | **127 / 384** |
| Null-resource controls | **128**; no contacts; original output retained |

Placement seed **66** failed to distinguish the inputs because no contact occurred for any of the three resources within the horizon. This is an important limitation, not a failure to be omitted.

The placement holdout is independent of the graph-seed search, but all placements use **the one already-selected target graph**. The result is **not** a generalization claim across arbitrary worlds.

## Archive and test evidence

- All **77 automated unit tests passed** (62 previous + 15 G-007 tests).
- Six witness worlds were archived in `exchange_world.sqlite`: three contact enabled and three contact disabled.
- All six stored histories replay using the G-006 contact transition and **original G-001 rewrites**; witness event totals are 3, 3, 3, 4, 5, and 9 (including initialization and one encounter).
- `genesis_exchange.py verify` independently recomputes the selected candidate and randomized holdout and checks each stored archive. The report is self-hashed for integrity checking, but a self-hash alone does not provide external cryptographic authentication.
- Original source files `genesis_kernel.py`, `genesis_contact.py`, `genesis_explorer.py`, `genesis_resilience.py`, `genesis_functional.py` and `genesis_recovery.py` match Seed 0.6 byte-for-byte.

## Interpretation and limitations

This experiment shows that a resource's **type** can have a causally traceable effect at a nonadjacent observation port after contact and native rewriting. This is a narrow form of information/symbol propagation.

It **does not** show productive resource uptake, a reusable computation over repeated input streams, recovery of the lost G-004 function, reconstruction of deleted material, an organism, a resource economy, metabolism, autonomy, or reproduction.

Additional caveats: forced colocation in the primary witness, finite horizons, post-selection on the target, artificially generated initial graphs, the contact law is an experimental extension, and the G-006 free-port selection remains sensitive to agent IDs. Output disappearance is not proof of a useful constructive function.

## Next investigation — G-008: constructive resource assimilation

Require a *positive* contact-mediated effect, not merely signal-triggered loss:

1. Measure an output function that **continues to work** after environmental contact and a subsequent disturbance.
2. Verify that useful resource-derived material contributes to the maintained operation, with a provenance trace and an otherwise identical **resource-ablated** comparison.
3. Repeat inputs and disturbances, require multiple successful operating cycles, and measure whether resource usage and graph size remain bounded.
4. Assess scheduler policies and ID relabeling, separating a true invariant from the contact rule's lexical tie bias.
5. Keep native rewrites and resource-accounting rules separate from any new candidate environmental physics.

Do not label any positive output result 'life' unless independent evidence establishes persistence, boundaries, resource processing, and heritable reproduction.
