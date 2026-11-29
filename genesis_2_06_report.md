# Genesis G-206 — A Second Native Input Without External Rewiring

## Result

The same extracted module can process a second preloaded input at a different
original boundary, without external rewiring. Of 1,572 active second-input
contexts, 984 consumed the second input in an ordered native interaction with
the module's remaining structure or agents with module ancestry. In 320 contexts,
this also changed an untouched output boundary relative to an inactive-second-
input control. Both results held under all four tested scheduling policies.

The output-changing cases consumed previously untouched original module agents.
They demonstrate finite sequential processing using remaining structure. They do
not establish reuse of the same input port, restoration of the original function,
or indefinite input handling.

## Inherited basis and scope

The G-205 package was verified before extension. Its 96 successful routes were
considered as first-input operations. Each route identifies an original module
input boundary, a separate output boundary, and one input auxiliary endpoint
that becomes connected to that output.

For each route, every other original boundary was considered as a second-input
location. Two routes have only two original boundaries and therefore offer no
eligible location. The resulting screen contains **524 placements across 94
routes, 56 occurrences, and 17 motif codes**. The underlying G-204 sample contains
58 occurrences and 18 motif codes; G-206 does not claim equal coverage of all of
them. Repeated occurrences and different placements are retained as separate
contexts, not treated as independent random samples.

There is one prepared instance of the extracted module in each graph. The
second-input apparatus does not insert another prepared module copy. All
inherited files and the founding six-rule kernel remain unchanged. The kernel
SHA-256 remains
`67ae1afcbac32ca8d6422c95c331dfda5bba367cda8d6d4cfd2b85b9cec1ace2`.

## Native release mechanism

The first operation uses the G-205 binary stimulus and routing configuration,
with a gamma payload and a gamma receiver at the selected output. They form a
gate. Before execution, the payload's first auxiliary holds the principal port
of the second input; the receiver's second auxiliary connects to the selected
second module boundary. Their other auxiliaries terminate at two labelled,
inert acknowledgement anchors.

The first module operation connects the payload and receiver principal ports.
Their gamma-gamma annihilation then performs the kernel's crossed auxiliary
gluing: it connects the original second input to the second module boundary and
pairs the two acknowledgement anchors. This is the first-output event and the
release of the second input. The second input is an agent that already existed
in the initial graph, not an agent injected after the first operation.

Every configuration is closed before its first rewrite. Afterwards execution
calls only `Universe.rewrite`; no host insertion, reconnection, protection of
agents, or phase-dependent event filtering occurs. Closure is checked after every
retained event.

## Contexts and observation contract

Each placement has five prepared contexts:

- An active second input of epsilon, gamma, or delta. Binary second inputs have
  two inert auxiliary anchors.
- A passive second-input endpoint, leaving the same gate and first operation
  present. This is the matched output baseline for all three active species.
- A blocked first input, with an epsilon second input still loaded. Two inert
  blockers replace the first input-to-module wire before execution. This tests
  dependence of second-input release on the first operation. It is not repeated
  separately for gamma and delta second inputs.

Each graph runs with ascending complete batches, reverse complete batches,
minimum-ID serial selection, and maximum-ID serial selection. Limits are 256
rewrites and 160 agents per run. Normal form is checked before reporting a limit,
including termination exactly at the step budget. No retained run hit a bound.

The certificate distinguishes two outcomes. **Sequential contact** requires that
the first stimulus is consumed, the exact gamma gate subsequently fires, and only
then the original second stimulus interacts with an original module agent or an
agent carrying original-module ancestry. A contact with the gate or an unrelated
scaffold does not qualify. **Sequential response** additionally requires a
changed immediate attachment at at least one untouched original spectator
boundary, compared with the passive-second control.

The spectator descriptor is a neighboring species and port, or another fixed
boundary label. Input auxiliary probes and gate acknowledgement anchors are
excluded from this response count. Complete endpoint graphs are compared
separately, preserving all retained inert labels, species, and port indices.

## Results

| Second input | Placements | Sequential contacts | Dormant second inputs | Sequential responses | Rewrites across four policies |
|---|---:|---:|---:|---:|---:|
| epsilon | 524 | 328 | 196 | 108 | 13,656 |
| gamma | 524 | 328 | 196 | 106 | 12,720 |
| delta | 524 | 328 | 196 | 106 | 12,664 |
| Active total | 1,572 | 984 | 588 | 320 | 39,040 |

All active contexts consumed the first stimulus and fired the gate. Every second
input was initially dormant. Every observed second contact obeyed
`first stimulus < gate release < second contact`, and its first active pair
appeared only at or after gate release. The gate agents themselves carried no
module ancestry.

The 524 passive-second contexts acknowledged the first operation but never
consumed the passive second endpoint. The 524 blocked-first contexts never
consumed the first stimulus, fired the gate, or consumed the second input. These
controls used 10,416 and 6,224 rewrites respectively across the four policies.

All **10,480 main runs** reached normal form. For each of the 2,620 prepared
contexts, all four policies produced the same exact labelled endpoint. Peak
population was 42 agents. Sequential contacts occurred in 12 motif codes;
sequential output responses occurred in 11. Finite policy agreement is not a
proof about every possible schedule or a general fairness theorem.

In the forward-batch run for each second-input species, 160 contacts consumed a
previously untouched original module agent, and 168 consumed a newborn agent
with module ancestry. Ancestry is propagated through native births; commutation
can combine module and context ancestry. These newborns are therefore not
automatically certified regenerated interface cells.

All 108/106/106 output-response cases belong to the original-agent group. The
newborn-partner group had no detected change under the specified spectator
observation. That negative observation does not exclude deeper graph changes or
responses under a different observation contract.

## Concrete witness

Placement 4 uses source root 3, motif root 279, at selected growth round 6
(G-204 occurrence 2). Its first input is delta at boundary 0, routing through
boundary 1; the second input is epsilon at boundary 2.

In the retained forward-batch trace, using zero-based event indices, the first
stimulus is consumed at event 3, the gamma gate fires at event 4, and the second
input interacts with original module agent 6, a delta, at event 7. The run reaches
normal form after 11 rewrites. Untouched boundary 3 ends at epsilon principal
port 0; its passive-second counterpart ends at delta auxiliary port 1. The two
acknowledgement anchors are paired in both cases. The original second input,
ordering, partner ancestry, and changed boundary are all explicitly replayed.

## What the experiment says about reuse

The gate and each accepted input are consumed. The input interface for the
second operation is a different original boundary. No permanent interface label
identifies a regenerated version of the original first-input port, and no
restoration contract for that port is certified.

A limited structural diagnostic compares the complete induced open graph of
all live agents with module ancestry against the original open internal graph.
It finds no match just after the gate or at termination in any first-enabled
context. In 152 blocked-first contexts the original open shape remains at
termination. This diagnostic ignores external boundary labels and can include
mixed module/context descendants; it neither certifies nor disproves reusable
subcircuits, renewed interfaces, or further input processing elsewhere.

Separate positive controls use one initially connected, two-cell module. The
first input consumes the first cell and opens the same kind of native gate; the
preloaded second input then consumes the remaining cell. Inactive-first and
inactive-second controls provide the corresponding negative results. The four
control contexts, under four policies, certify 16 runs and 20 events. Their
accounting explicitly reports finite cell consumption and no restored module.
They show why a second successful operation alone is insufficient evidence of
renewal.

## Audit and reproduction

The auditor reconstructs all initial agents and edges from the inherited source
and gate specification, without calling the preparation or execution functions.
It replays every event under the declared scheduler, recomputes ancestry,
milestones, observations, structural diagnostics, exact endpoints, and context
coverage. It binds the source evidence to the unchanged G-205 manifest and
kernel hashes. The kernel and graph canonicalization routines are shared;
this is internal software verification, not independent external mathematical
review.

Certificate accounting is **55,680 main events + 20 designed-control events +
116 inherited baseline events = 55,816 audited events**. Mutation tests reject
fabricated stage ordering, false module ancestry, modified preparation or final
states, missing placements or controls, altered output contracts, omitted or
inflated batches, incorrect provenance, and mislabeled budget termination.

The combined suite passed **68 tests** on Python 3.14.4. Two fresh runs of both
research and audit regenerated their evidence files byte-for-byte. All **2,911
inherited manifest entries** remained byte-identical, including the kernel.
These results and exact hashes are recorded in `g206_validation.json`, with the
complete test transcript in `g206_tests.txt`.
The full historical suite is outside this continuation's validation scope.
`G206_FILE_MANIFEST.json` verifies all inherited G-205 artifacts and the new
G-206 package. Reproduction commands are in `README_G206.md`.

## Next question

G-207 should specify a permanent or natively regenerated input-slot locator and
test two applications of the same labelled input/output contract. Require a
resource ledger that distinguishes untouched original cells, consumed gate
material, and rebuilt operational structure. The present evidence supports
bounded sequential residual processing; restoration and sustained renewal
remain open.
