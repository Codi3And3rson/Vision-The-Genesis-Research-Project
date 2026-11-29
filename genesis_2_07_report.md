# Genesis G-207 — Exact Same-Interface Restoration and Reuse

## Result

None of the sampled G-204 modules restored and reused the same labelled input
interface in the tested two-input continuation contexts. The screen covers
**3,008 prepared contexts and 12,032 runs**, including both the original extracted
modules and their passively normalized states. Every run reached normal form.
No exact whole-module restoration was found after the first input and before
the second, at second-input consumption, or at the terminal input slot.

A separate one-agent gamma-loop control reproduces the native regeneration
mechanism already described in G-066. It restores the same input role, produces
the same independent output twice, and spends no untouched original module or
support structure during the second operation under reverse-batch and maximum-ID
scheduling. Minimum-ID and forward-batch scheduling consume the second input too
early. All delta-control schedules enable that input before restoration is
complete, so no causally protected readiness result is claimed.

Thus the detector can recognize genuine finite core renewal, but G-207 has not
found that behavior in the extracted motif family. This is a bounded result for
the declared input contexts, not an impossibility theorem for the kernel or the
motifs under every possible controller.

## Same interface and resource contract

An interface is a named role in a complete indexed port graph, not a permanent
agent ID. The module template records every internal agent's species, every
internal edge with its port indices, and every external cut port. One cut is
named `input`; all other cuts keep their original boundary labels. The input
role initially meets token 1, must later meet token 2 under an explicit
species- and port-preserving bijection, and finally meets a passive tail endpoint.
Every spectator endpoint remains fixed throughout these comparisons.

Matching starts from all named boundary endpoints. It cannot select an unrelated
copy elsewhere in the graph or silently ignore a disconnected module component.
This matters for two normalized occurrences whose internal graphs have multiple
components. Every component in the sample meets a named boundary.

Acceptance requires all of the following:

- The initial module matches its full template and both input tokens are
  consumed in order.
- Immediately before token 2 is consumed, the complete template is restored
  with token 2 at the same input role; at termination, the complete template is
  restored again with the tail at that role.
- The first completed output is independent, native-born, and unchanged during
  the second operation. The second output has the same exact open graph shape.
- Every live agent is accounted for as restored module, surviving prepared
  context, or a separate native output. No unexplained material or surviving
  original module fragment lies outside the restored body.
- From token 2 consumption onward, no original module agent is consumed. No
  original non-input support agent is consumed anywhere in the run.

The last condition directly excludes spending untouched original cells during
reuse. Stable original scaffold is not rejected merely for surviving, provided
it remains part of the exact restored body and is not consumed during the second
operation. Full turnover, where every restored body agent is newborn, is recorded
as an additional stronger property. The successful loop controls satisfy it.

Restoration at actual consumption and restoration before enabling are distinct.
The audit records every post-event state where token 2 is already an active pair
but the exact module is not restored. Any such state disqualifies the stronger
`causally_ready_reuse` result, even if the scheduler later chooses cleanup first.

## Prepared input contexts

The inherited source contains 58 occurrences, 18 motif codes, and 376 boundary
labels. Both raw extraction states and G-204 passive normal forms are tested.
Each state is a distinct declared template; a normalized template is not
substituted for the raw one during comparison.

At every boundary, attach a gamma or delta first token by its principal port.
Attach a second token of the same species to either auxiliary 1 or auxiliary 2
of the first. The other auxiliary leads to a passive output observer. The second
token has the same continuation orientation: one auxiliary leads to a passive
tail, the other to its own output observer. Epsilon is not included as a queue
token because it has no auxiliary continuation port.

The original module is present once. No future module copy, active gate bank,
or renewal circuit is prepared. Passive anchors connect their own principal port
to auxiliary 2 and use auxiliary 1 as their observable endpoint. They are inert
by topology, not by scheduler protection.

Every graph is fully prepared and closed before its first rewrite. During
execution the only graph-changing operation is the unchanged kernel's
`Universe.rewrite`. There is no runtime insertion, host reconnection, selective
protection of module agents, or externally controlled phase change.

Four policies are checked: ascending complete batches, reverse complete batches,
minimum-ID serial selection, and maximum-ID serial selection. Limits are 256
rewrites and 160 agents, with conservative complete-batch growth reservation.
No sampled run reached either limit. Comparisons occur after every rewrite,
including within a batch, and immediately before second-input consumption.

## Motif-screen results

| Template | Prepared contexts | Runs | First token consumed | Second token consumed | Any restoration before second | Exact terminal restoration | Native rewrites |
|---|---:|---:|---:|---:|---:|---:|---:|
| Raw extraction | 1,504 | 6,016 | 3,392 | 2,584 | 0 | 0 | 29,240 |
| Passive normal form | 1,504 | 6,016 | 3,392 | 2,584 | 0 | 0 | 12,856 |
| Total | 3,008 | 12,032 | 6,784 | 5,168 | 0 | 0 | 42,096 |

Consumption counts in this table count policy runs, not independent statistical
trials. No run matched the exact interface immediately before its second
consumption either. All four policies agreed on the complete labelled terminal
graph for each prepared context.

Second-token consumption alone is therefore insufficient. In these contexts it
never coincides with the specified restored module. The absence of a match
already fails the restoration criterion, independently of the stricter resource
ledger. Fixed spectator labels prevent apparent recovery obtained merely by
permuting output roles or selecting a similar subgraph at another boundary.

## Native renewal control and its timing limit

The separate control contains one gamma core whose auxiliaries 1 and 2 are
connected to each other. Two delta tokens carry the continuation and independent
output endpoints. A gamma-delta interaction creates two deltas and two gammas;
the original core loop connects the newborn deltas' principal ports. Their
delta-delta annihilation completes an auxiliary loop on each newborn gamma.
One gamma is the regenerated core, and the other is a separate output.

For each continuation orientation, reverse-batch and maximum-ID policies complete
cleanup before selecting token 2. The exact core and input-role map is present
at that selection and again at termination. All original core material is gone;
there are no future original core cells to spend.

| Delta queue policy | Restored before actual second use, both orientations | Never enabled prematurely |
|---|---:|---:|
| Forward complete batch | 0 / 2 | 0 / 2 |
| Reverse complete batch | 2 / 2 | 0 / 2 |
| Minimum-ID serial | 0 / 2 | 0 / 2 |
| Maximum-ID serial | 2 / 2 | 0 / 2 |

In the first orientation's reverse-batch witness, the native trace is
`(1,2), (7,8), (3,9), (11,12)`. Original core 1 maps to core 9 after two events,
then to core 13 after four. Every map preserves the principal input port and the
auxiliary self-loop. Output agents 10 and 14 are separate newborn gamma loops.
All three passive observers survive; both original delta tokens and original
core 1 are consumed. The complete ledger is six initial agents, eight births,
eight consumptions, and six final agents: one core, two outputs, and three inert
observers. There is no unaccounted material.

Token 2 is already enabled after the first event, before core 9's loop is
complete. Reverse-batch and maximum-ID selection happen to choose cleanup first;
the other policies select the premature interaction. All delta runs still have
the same terminal topology, illustrating why terminal convergence is weaker
than restoration at each use. No host delay or selective event filtering is used
to obtain the successful schedules.

Gamma-token versions consume the first token but do not yield reusable service;
blocked-first delta versions perform no rewrite. These six control contexts
cover 24 runs and 40 events. This is a reproduction of the G-066 mechanism with
closed inert observers and explicit interface accounting, not a newly discovered
regenerative member of the G-204 sample. The tokens supply finite material and
continuation wiring; arbitrary runtime arrival and autonomous input sourcing are
outside the experiment.

## Detector controls and limitations

Two retained G-064 closed oscillators each execute two exact, fully turned-over
cycles under their retained schedules: four cycles and 16 events. They have no
exposed input interface and are never counted as input-reuse successes.

The G-206 two-cell positive apparatus is reused as a negative restoration
control. It accepts two inputs by spending two distinct original cells, so its
second operation explicitly fails the no-reserve interpretation. Its four
retained policy runs contain 12 events. Static detector fixtures separately check
slot permutation, wrong port indices, missing labels, extra boundary cuts,
context agents substituted for module agents, and disconnected open components.
Static relabellings are unit fixtures, not native regeneration claims.

The motif screen tests two identical binary inputs in a simple continuation
queue. It does not enumerate all input encodings, mixed-species sequences,
controllers, internal modifications, or native readiness mechanisms. No
universal impossibility follows from its negative result. The separate loop
control demonstrates that the unchanged kernel can regenerate a small input
interface, but does not provide a schedule-independent gate or renew a larger
service apparatus.

## Audit and reproduction

The audit reconstructs prepared graphs from inherited source edges, replays
every declared event and scheduling batch, checks resource bounds, and recomputes
the interface maps, material ledger, readiness violations, and acceptance flags.
The audit also uses a separately implemented fixed-point constraint matcher and
requires it to agree with the experiment's traversal matcher, including on absent
matches. Every returned map is checked against all template species, indexed
edges, and named external endpoints. The original kernel and canonical graph-code
routines are shared. This is internal software verification, not external
mathematical review.

Certificate accounting is **42,096 motif events + 40 loop-control events + 28
detector-control events + 116 inherited baseline events = 42,280 events**.
Source evidence and the unchanged kernel are bound to the G-206 manifest hashes.
Corruption tests cover fabricated maps, hidden or misclassified resources,
false turnover, premature readiness, missing cases, modified preparation,
incorrect trace batches, and stopping boundaries.

The 41 targeted G-207 and kernel tests passed on Python 3.14.4. Two fresh
generations reproduced both evidence files byte-for-byte, and all 2,926 inherited
manifest entries remained unchanged. `g207_validation.json` records the exact
hashes and test scope. `g207_tests.txt` and `g207_demo.txt` retain the transcripts.
`G207_FILE_MANIFEST.json` verifies inherited and new artifact bytes; the founding
kernel SHA-256 remains
`67ae1afcbac32ca8d6422c95c331dfda5bba367cda8d6d4cfd2b85b9cec1ace2`.
The full historical test suite is not claimed. Commands are in `README_G207.md`.

## Next question

G-208 can test whether native readiness protection can itself be restored within
the complete module boundary, without a prepared per-input bank of gates or
service cells. The same exact slot mapping, all-material ledger, and rejection
of premature enabling should remain part of the acceptance contract.
