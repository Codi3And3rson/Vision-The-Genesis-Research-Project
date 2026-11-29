# Genesis Scientific Report — Objective G-065

**Date:** 24 November 2026  
**Objective:** Schedule-independent open recurrence: complete restoration of a native connected service organization, with external input, independent receipt and no preinstalled future stages.

## Executive finding

**Partial progress; no complete open recurrence witness.** An enumerative screen of 12,338 distinct four-agent connected open gamma/delta port graphs and seeded sampling of 1,916 distinct larger open graphs found no exact initial return under the selected minimum-ID schedule. Eighteen larger runs reached a later repeated topology, but none of those repeated-state entries was both connected and open. Two inherited closed G-064 witnesses have longer non-restoring execution prefixes and capacity-blocked choices; both admit 128 consecutive commutations, growing from four to 260 agents. An 80-design open-service construction screen yielded no receipt or restored core under the selected schedule. The original kernel is unchanged.

**Exact invariant:** total agent-count parity is conserved by all six native rules. This excludes a completely restored service that consumes one agent and leaves all other population counts unchanged, irrespective of scheduling. It is a theorem about the existing kernel, not a claim of novel mathematics outside Genesis.

## G-065A — open topology screen

Enumerate every connected four-agent gamma/delta partial port matching with designated gamma–delta principal pair (1,2); exclude fully wired graphs. Deduplicate using the exact port-index-preserving canonical encoding inherited from G-064. Run the first enumerated labeling of each isomorphism class under minimum-ID scheduling, at most 16 rewrites, pre-step population threshold 14 (a final commutation can exceed it), capacity 32. No runtime graph edits. This is exhaustive enumeration of the specified initial graphs, NOT exhaustive scheduling. Quiescence is conclusive for the selected execution only; bounds are unresolved.

| Raw candidates | Distinct | Quiescent | Population bound | Step bound | Initial returns | Later repeated shapes |
|---:|---:|---:|---:|---:|---:|---:|
|25,200|12,338|7,592|4,726|20|0|0|

## G-065B — larger mixed-symbol sampling

For n=5 and n=6, generate 4,000 attempts each using Python Random(6500+n), fixed initial gamma–delta pair, remaining agent symbols independently sampled from gamma, delta and epsilon, shuffled free ports and a random even number of connected endpoints leaving at least one port free. Reject disconnected candidates and deduplicate exact graphs within each size. The minimum-ID execution uses at most 20 rewrites, pre-step population threshold 18, capacity 32. For repeated shapes, examine the state at the first occurrence of that exact shape; none is both connected and open. This is a biased finite sample, not a uniform sample of isomorphism classes or a general impossibility proof.

| n | Attempts | Disconnected | Duplicates | Distinct | Quiescent | Population bound | Step bound | Later repeats | Initial return |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|5|4000|2781|19|1200|813|343|31|13|0|
|6|4000|3283|1|716|534|167|10|5|0|

Combined: 14,254 distinct starting graphs, 8,939 quiescent, 5,236 population-bounded, 61 step-bounded, 18 later repeats. None restores the initial graph under the chosen policy. No recurrent open motif was identified.

## G-065C — closed recurrence scheduling audit

For each of the two G-064 witnesses enumerate all enabled-pair choices using a memoized exact labeled state DAG. Stop at first return of the original port graph with all original IDs absent, earlier quiescence, an eight-rewrite depth bound, or a selected commutation that would exceed capacity 16. Count paths/prefixes, not random trials. In each witness 488 unique states are visited and the exact counts are: 140 successful first returns, 2,574 depth-bound prefixes and 70 capacity-blocked choices. A capacity-blocked choice is a mathematically active pair not executable under the selected finite budget; other active pairs can still be executable. This does not prove permanent divergence for any prefix.

Independently, run the policy 'choose the minimum-ID gamma–delta active pair, if present'. Each witness executes 128 consecutive commutations, increasing population from 4 to 260 and retaining further commutation choices at termination. At capacity eight, each executes two commutations before further commutation is blocked, while both annihilation types remain executable. Thus a native scheduler is not structurally compelled to choose the successful four-step cycle, and the recurrence can exceed a finite population budget. No infinite or fair-scheduler divergence theorem is claimed; the commutation-only policy may starve other enabled pairs. Fuel is finite in every run.

Single-wire openings: remove each of six original edges in each witness at initialization, then audit all enabled choices through eight rewrites, capacity 16, targeting restoration of that cut graph with all original agents replaced. Across 12 controls: 1,236 memoized states (sum across independent audits), zero full returns, 40 quiescent paths, 2,152 depth-bound prefixes, 298 capacity-blocked choices. No general impossibility follows from the bounded prefixes.

## G-065D — material-accounted open service screen

Every native rewrite removes two agents and creates zero, two, or four. Hence N_after - N_before belongs to {-2,0,+2} and N_t = N_0 mod 2. In a closed accounting of the initialized world, a service returning to precisely its former agent population cannot consume a single incoming agent with no residual output and no changes to other agent populations: that would imply net -1, a contradiction. This applies equally to epsilon interactions. A compensating outgoing agent, another consumed agent, or some other population change is necessary; parity is necessary but not sufficient for a functional service. External host insertion after initialization would fall outside this closed accounting and is not used.

Test a parity-balanced two-clean-delta input format. For each G-064 four-agent motif, delete two edges at initialization. Reject 12 disconnected core configurations. For each of the 18 connected cores, choose two of the four free ports for the token principals (at least one core principal required); 68 input-port choices lack a principal and are skipped. Attach two independent gamma/delta marker auxiliary ports to the remaining two boundary ports, testing both assignments. Each of the 80 resulting configurations contains eight agents initially. Target: both tokens consumed, all four initial core IDs replaced, exact port-preserving isomorphism to the four-agent cut core, and two surviving original markers linked to each other only at auxiliary 1 as a separate quiescent receipt. Test under minimum-ID scheduling, 16-rewrite bound, pre-step population threshold 20, capacity 32. All 80 runs quiesce without any receipt or fully restored core at any observed state. This is a finite selected family, not an exhaustive search of service designs or schedules. It does not use the G-063 token protocol; it is a new two-agent input format.

## Integrity and limitations

Original kernel SHA-256: `67ae1afcbac32ca8d6422c95c331dfda5bba367cda8d6d4cfd2b85b9cec1ace2`. All inherited file bytes are preserved. Six G-065 tests reproduce both screens, audit counts, and replay representative native traces, verify explicit isomorphism witnesses and test all six rule parities. The parity proof is independent of those tests. No runtime host graph edits occur; the host only provisions initial universes and selects native active pairs. No reusable authorization service, independent intelligence, life, or self-replication is established. Earlier closed oscillators remain valid existential recurrence witnesses. The selected graph sizes, sampling distribution, policies, bounds, and two-token service interface are research design choices.

## Next objective — G-066: parity-balanced material exchange

Design a small native transducer with an explicitly conserved material budget, a common input format, and independently observable output. First establish exact graph restoration of the entire service core after each exchange (including all auxiliary wiring), while a token is transformed into an outgoing carrier or two input agents are consumed and the correct output material is accounted for. Enumerate all schedules within the cycle, reject premature receipt, verify marker persistence and independent output, and attempt repeated cycles without preinstalled future service infrastructure. Test one-agent unbalanced controls against the parity theorem. Do not assume parity suffices, and do not claim indefinite reuse without a proof and fuel accounting.

## Reproduction

Verify archive before regenerating outputs: `python g065_verify_package.py`. Reproduce experiments: `python g065_open_recurrence.py`. Run tests: `python -m unittest test_g065 -v`. The archived JSON contains the full summary, selected native traces, explicit maps, representative first-return and bounded prefixes, and initial/terminal graph states. It does not contain every screened initial graph; those are reconstructed by the deterministic experiment.
