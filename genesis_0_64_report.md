# Genesis scientific report — G-064

Date: 24 November 2026

## Objective and finding
G-064 asks whether the functional receiver and supporting infrastructure of G-063 can regenerate without a preinstalled future-stage bank. The full service objective remains unresolved. A separate, exact positive result establishes a closed, fully regenerated four-agent port graph under a selectable native execution order. Two non-isomorphic initial graphs return to their entire original topology after four rewrites, with all starting agent identities consumed and no external graph intervention. They are oscillators, not verified authorization services, and restoration is not guaranteed under arbitrary enabled-pair scheduling.

## Immutable kernel and inheritance
The G-063 manifest verifies 716 files, of which 708 were inherited from G-062. All five inherited G-063 tests pass. The original genesis_kernel.py SHA-256 remains `67ae1afcbac32ca8d6422c95c331dfda5bba367cda8d6d4cfd2b85b9cec1ace2`.

## G-063 full-scaffold resource audit
Replayed the actual eight-stage success trace with independent native rule, state hash, birth and consumption accounting. 140 initial agents, 170 wires; 28 final agents, 11 wires. Sixteen gamma-delta commutations create 64 native agents; 24 delta-delta and 48 gamma-gamma annihilations plus the commutations consume 176 agents total. Thus 140 + 64 - 176 = 28. Twenty-seven original agents remain and exactly one native-born agent remains (gamma receiver 203). Both terminal reserve delta cleaners (19,20) were present initially and their four auxiliary ports are free. Eight receipt connections persist. No active pair remains. This is not a regenerated full service graph; the final receiver does not have native ninth-stage infrastructure. Excluding spent inputs and receipt records cannot make absent active support circuitry reappear.

## G-064A bounded recurrence screen
Enumerate connected gamma/delta port graphs with designated agents 1 gamma and 2 delta linked principal-to-principal. For 2 and 3 agents allow all partial matchings of remaining ports, including same-agent distinct-port loops; for 4 agents require perfect matchings. Vary all remaining agent symbols. Discard disconnected graphs and deduplicate up to symbol- and port-index-preserving isomorphism. Canonicalization traverses each component from each possible root in fixed port order, takes the lexicographically minimum labeled adjacency encoding and sorts component encodings. This is exact for these finite port graphs, including free ports. For each first-enumerated labeled representative use the minimum active-pair-ID scheduler. Stop upon quiescence, first repeated topology, pre-step population >20, or 24 rewrites, with capacity 32 and fuel 32. A repeated topology excludes fuel, tick and monotonically increasing next_id; those are separately accounted resources, not graph structure. The scheduler is ID-dependent, so deduplication is not a proof of all behaviors of all labelings. This is not exhaustive over epsilon nets, partially wired four-agent nets, larger graphs, or all schedules.

| Agents | Wiring | Raw connected labeled candidates | Distinct graphs | Quiescent | Size bounded | Step bounded | Repeated shape | Return to initial shape |
|---:|---|---:|---:|---:|---:|---:|---:|---:|
|2|partial|10|10|4|6|0|0|0|
|3|partial|384|384|200|184|0|0|0|
|4|perfect|3600|1763|658|1029|36|40|2|
|Total||3994|2157|862|1219|36|40|2|
The 38 remaining repeated-shape cases returned to a later state rather than their initial graph. Bound-limited cases are inconclusive. The two initial-return witnesses below are distinct according to the exact canonical encoding.

## Exact witness A
Agent symbols: 1 gamma, 2 delta, 3 gamma, 4 delta. Initial edges (agent,port):
```
(1,0)--(2,0)
(1,1)--(1,2)
(2,1)--(4,1)
(2,2)--(3,1)
(3,0)--(4,0)
(3,2)--(4,2)
```
Native schedule: (1,2), (3,4), (5,6), (7,11). Rules: gamma-delta, gamma-delta, delta-delta, gamma-gamma. Agent counts: 4,6,8,6,4. Wire counts: 6,9,12,9,6. Resulting bijection 1->8, 2->9, 3->12, 4->10 preserves each symbol and the complete set of indexed port edges. All originals consumed. Witness B changes the edges (2,2)--(3,1) and (3,2)--(4,2) to (2,2)--(3,2) and (3,1)--(4,2), respectively. Its schedule is the same and bijection is 1->8, 2->10, 3->12, 4->9. Initial and terminal states, exact maps and native traces are archived.

## G-064B scheduling and damage controls
For each witness independently explore every enabled-pair choice through four rewrites (or earlier quiescence). Each has exactly 35 length-four paths: five restore the entire graph with no original identities, twenty end with eight agents, and ten end with twelve agents. Thus 5/35 is the fraction of four-step execution orders restoring the graph, not a probability under a random scheduler. Non-restored paths may recover later; no infinite divergence claim is made. This refutes four-step restoration under every scheduler. For each witness remove each of its six initial edges in a separate initialized graph; compare to the original uncut target. Each six-cut cohort has 77 paths/prefixes: 26 end with 12 agents, 40 with 8, 10 with 4 nonisomorphic or otherwise rejected states, and 1 quiesces early. None restore within four steps. Controls test the specific four-step restoration criterion, not general recoverability. No runtime host graph edits occur.

## G-064C long-run bounded regeneration
Initialize each witness with capacity 8 and fuel 1024, and execute minimum-ID active pairs for 256 cycles. Both complete all 1024 rewrites. Each cycle restores the shape and replaces all four agents, verified by explicit bijection and independent replay. Each run: 512 commutations, 256 delta-delta and 256 gamma-gamma annihilations; 2048 births and 2048 consumptions; peak 8 agents; final 4 agents, 6 wires, fuel 0. Across the two runs, 512 cycles, 2048 rewrites, 4096 births and 4096 consumptions. Fuel, tick and IDs do not recur. Exact structural isomorphism also supplies a conditional repeatability argument: if sufficient fuel and capacity remain, transport the four enabled rewrite choices through the bijection, yielding another isomorphic state by label-invariance of the local rules. This proves existence of a repeatable schedule, not that all schedules or every ID-based schedule repeat indefinitely. The actual minimum-ID policy was verified for 256 cycles per witness.

## Interpretation and limitations
These closed motifs regenerate their complete topology; they have no free ports and do not receive tokens, produce external receipt records, select their own scheduler or regenerate G-063's functional scaffold. They establish structural turnover, not replication into two structures, autonomous life, intelligence, or resource independence. They are hand-initialized graphs discovered in a finite enumerative screen. The exact four-step recurrence is schedule-sensitive. In G-063 the full service infrastructure remains consumed and preinstalled, so G-064 is partial progress on its declared functional goal. An initial verification-test failure was a JSON dictionary integer/string key mismatch, corrected by comparing JSON-normalized structures; all ten G-063 and G-064 tests then pass. Tests include independent native hash replay of every long-run event, port-preserving explicit maps, 64 relabeling checks, repeated search and cut audit, and full G-063 scaffold accounting.

## G-065 — Schedule-independent open recurrence
Find a recurrent connected native motif with an exposed service interface and no preinstalled future stages. First establish exact restoration under all enabled-pair schedules within a bounded cycle or identify a native causal gate that structurally eliminates non-restoring alternatives. Then test interaction with a standardized input and independent receipt output, checking preservation or native reconstruction of the complete internal service graph at each boundary. Account for fuel and material, distinguish finite testing from a proof, and do not treat the closed oscillator as a functional receiver.

## Reproduction
`python g064_recurrence.py` regenerates g064_results.json. `python -m unittest test_g064 test_g063 -v` runs ten tests. `python g064_verify_package.py` checks the complete inherited manifest and kernel. Run integrity verification before modifying or regenerating archived artifacts. All runs use the original kernel and only native Universe.rewrite during execution.
