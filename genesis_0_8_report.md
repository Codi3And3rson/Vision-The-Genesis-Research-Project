# GENESIS — G-008: Transient Resource-Driven Interaction

**Experiment:** G-008 / Seed 0.8  
**Date:** 2026-11-22  
**Result:** Repeated externally supplied contact can extend native graph rewriting and produce surviving mixed-provenance structures, but **does not demonstrate functional resource assimilation, repair, self-maintenance, or life**.

## Hypothesis

Can additional graph material, supplied from outside a target, participate in lawful computations more than once, and does that effect exceed what would occur without contact?

The desired longer-term outcome is constructive resource assimilation: a structure using externally available components to retain a demonstrable function after material loss. G-008 tests **only a necessary preliminary condition**—finite resource-driven reactivation and provenance of newly produced nodes. It does not measure a useful sustained input/output function or material-loss repair.

## Physics and experimental controls

- Original `genesis_kernel.py` and six interaction-combinator rewrite rules are **unchanged**.
- H1 uses the separately hypothesized G-006 contact mechanism: colocated independent structures may connect through free ports, with a lexicographic tie-break.
- H0 adds **the same resource symbols at the same time**, gives the same runtime fuel, and performs the same geometric encounter events, but disables new contact edges.
- Each world begins as a connected eight-agent graph generated with seeded pseudorandom port wiring. All graph components are placed at one lattice site by an **external experimental harness**. This is not spontaneous discovery.
- Two *external* supplies of one resource symbol (gamma, delta, or epsilon). After each, at most 24 original combinator rewrites are executed. A phase stops when no active pair remains.
- The independent observer marks descendants of target nodes with 1, resource nodes with 2, and children of rewrites involving both lineages with 3. These ancestry labels do **not** affect any physics or scheduling.
- Initial selection tests minimum-ID and maximum-ID rewrite schedules. After selection, 32 randomized rewrite schedules, 64 node-ID relabelings, and an eight-pulse stress test probe robustness.
- Every supply, encounter, and native rewrite in the six archived witness arms is hash-chained and independently replayable. `supply` is an explicit external experimental action, **not** a new physical law.

## Fixed search protocol and counts

| Measurement | Result |
|---|---:|
| Generated graph seeds | 2,400 |
| Eligible connected graphs with a free port | 1,190 |
| H0/H1 paired resource-type assays | 3,570 |
| H1 assays with a mixed-origin rewrite | 3,006 |
| H1 assays ending with mixed-origin descendants | 2,131 |
| H1 assays executing more rewrites than H0 | 2,499 |
| Transient candidates meeting prespecified thresholds on minimum-ID scheduling | 6 |
| Candidates also meeting those thresholds on maximum-ID scheduling | 6 |

The thresholds require: H0 inactive in phase two, H1 performs at least five rewrites in phase one and ten in phase two, the second phase has at least two mixed-origin rewrites, at least one mixed-origin descendant survives, peak graph size is at most 32, and both contacts occur. These are **activity and provenance thresholds**, not a biological viability metric.

The selected witness is **graph seed 218 with epsilon resource**. It was selected *from* the search population. Its behavior is therefore not an unbiased prevalence estimate.

## Selected witness: two-pulse comparison

| Input | Closed H0: phase rewrites | Contact H1: phase rewrites | H1 terminal agents | H1 mixed-origin descendants |
|---|---|---|---:|---:|
| Gamma | 10, 0 | 14, 1 | 20 | 9 |
| Delta | 10, 0 | 11, 8 | 24 | 17 |
| **Epsilon** | **10, 0** | **15, 13** | **8** | **5** |

Under H1 epsilon, the two phases contain **18 mixed-origin rewrites** in total. The H0 epsilon control contains none. After the two-pulse H1 epsilon experiment, **zero of the eight original node IDs survive**: mixed-origin descendants exist, but that is not evidence that the original individual or its function was preserved.

At the end of each phase all active pairs are exhausted. The system is **not** maintaining spontaneous activity without repeated external inputs.

## Robustness and stress tests

- Minimum-ID and maximum-ID rewrite scheduling both yield the selected two-pulse result.
- All **32/32** sampled randomized rewrite schedules meet the transient-candidate threshold on the selected graph. This does not establish scheduling invariance for all graphs.
- Only **44/64** relabelings of the same graph (renumbering agents while preserving connectivity) meet the threshold. The present G-006 lexicographic contact tie-break is not label-invariant; that is a real protocol weakness.
- Under eight successive external epsilon pulses, rewrites per pulse are **[15, 13, 7, 1, 0, 1, 0, 1]**. The final world has **zero agents**. Resource-driven activity does not sustain this chosen configuration.
- Delta and gamma also produce interactions with resource-derived descendants, but no demonstrated autonomous, bounded, repeatable functional output or repair.

## Integrity and reproducibility

- **93/93** automated tests passed (77 inherited tests plus 16 new tests).
- Six event-sourced witness worlds (`closed/open × gamma/delta/epsilon`) replayed and validated independently.
- The full search, random-schedule holdout, relabel holdout and eight-pulse stress can be recomputed from the JSON report by `genesis_assimilation.py verify`.
- All six core Seed 0.7 source modules were copied byte-for-byte; the original physics is not modified.

## Interpretation

**Demonstrated:** external material can join an existing graph through the experimental contact rule, influence a chain of native rewrites, and contribute ancestors to newly created graph components. Repeated external contact can restart computation after the same closed-world control has reached normal form.

**Not demonstrated:** a useful conserved input/output function, self-provisioning of resources, autonomous material uptake, structural or functional regeneration, indefinite stability, self-reproduction, ancestry of an organism, intelligence, or life.

The labels `mixed-origin` and `descendant` refer to bookkeeping over computational graph rewrites; they are not genetic inheritance in the sense of the original GGUF research objective.

## Proposed G-009: label-independent constructive functional assay

The next experiment should first remove or control the ID bias in the **experimental contact hypothesis**, *without touching the six founding rewrite rules*. A physically defensible contact rule should depend on geometry and seeded stochastic conditions, not arbitrary labels. Then:

1. Define an externally measurable function over multiple input pulses, fixed **before** screening candidates, and verify it under independent holdout problems.
2. Test deliberately damaged versions for true recovery of that function under material supply, and compare with identical resource-ablated controls.
3. Record actual material flow, boundedness, survival of functional substructures, and whether each restoration event depends on supplied resources.
4. Introduce repeated damage only after one-shot recovery is demonstrated. If none is demonstrated, report that negative result.

The objective is **evidence of useful function conserved through resource uptake**, not simply longer rewriting activity.
