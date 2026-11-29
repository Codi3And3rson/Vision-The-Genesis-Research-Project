# Genesis scientific report — G-057

Date: 24 November 2026

## Outcome: partial / negative for full acceptance

G-056's fixed-symbol causal barriers remain valid. G-057 tested whether free-port completion of the 28 matching-output candidates from G-056 could produce a shared binary normalizer. No candidate met the full goal. The new result is a set of one-sided clean-output candidates and explicit counterexamples to terminal-only cleanliness as a causal criterion.

## Integrity

The supplied G-056 package was verified before new files were added: 655 file hashes, 120 founding Python modules, 637 inherited G-055 files, and 104 native rewrites across 28 archived worlds. All 41 G-056 unit tests passed. Kernel SHA-256 remains `67ae1afcbac32ca8d6422c95c331dfda5bba367cda8d6d4cfd2b85b9cec1ace2`. Six new G-057 tests passed.

## Search protocol

Reconstruct the 28 matching candidates using the original G-056 motif, one-swap, helper-kind and variable-helper enumeration. In each candidate add exactly one wire between previously free ports, excluding observer 7 and newly created principal-principal initial interactions. Consider no extra agent or one extra gamma, delta or epsilon, which must participate in the added wire. Preserve all existing edges. Deduplicate labeled edge sets, fixed kinds and variable helper. Compare both input kinds under the inherited minimum-pair schedule, 65 rewrites, capacity 130. No graph edits occur after initialization other than native Universe.rewrite.

A second targeted pass adds one more wire, without additional agents, to each of the nine one-sided witnesses. It is not the full two-wire expansion: that broader attempt exceeded the execution budget and has no completed result.

| Metric | Single wire | Targeted second wire |
|---|---:|---:|
| Unique labeled designs | 2044 | 198 |
| Both probes valid | 1998 | 192 |
| Both matching native output symbols at dock | 1998 | 192 |
| At least one terminal clean output among matching pairs | 9 | 102 |
| Both terminal outputs clean | 0 | 0 |

The second pass candidates differ in wire count from the first. These are labeled designs, not graph-isomorphism classes. No general impossibility follows.

## Causal audit

For the nine first-pass witnesses, explore every enabled pair recursively, separately for each input and dock/receiver configuration. The common receiver replaces the observer auxiliary connection with its principal and adds two readout markers, exactly as in G-056; marker IDs depend on initial size. Each of the 36 audit cases has a 10,000-visited-node budget, 65 native rewrite fuel and capacity 130. Counts refer to execution paths, not independent physical graphs. Track cleanliness at the first appearance of a native-born matching-symbol principal at the interface, not merely at termination. For dock runs require terminal matching clean carrier as well; for receiver runs require the expected marker configuration at termination. These are screening predicates, not a complete proof of relay arming or receiver reaction identity. Earlier wrong-symbol arrivals are not separately tracked. Store an example failing path and terminal hash per case where observed.

Results: 120,072 visited path nodes, 40,428 completed terminal paths, 2,291 passing the screening predicate and 38,137 with dirty first matching-symbol arrival. Nine of the 36 cases were truncated by a resource bound; their counts are partial. Every one of the nine candidate designs has a recorded dirty-arrival counterexample. In particular candidate index 6 (gamma dock) has 72 complete paths, only 24 clean successes and 48 dirty arrivals, with no truncation. Thus terminal cleanliness under one schedule cannot substitute for a native causal barrier.

## Reproduction

From extracted archive root: `python -m unittest test_g057 -v`. This reruns both screens and one exact causal audit case, checks archive totals and verifies the immutable kernel. For all causal audit cases run `python g057_audit.py`. Original G-056 verifier expects exactly its old inventory, so use `python g057_verify_package.py` for the extended package. The G-057 verifier checks every original file against the inherited manifest and all new files against the G-057 manifest.

## Next objective — G-058

Design a new fixed-wiring barrier that explicitly prevents the first interface arrival until both auxiliary cleanup events are complete. Use causal counterexample-guided topology synthesis instead of optimizing terminal dock readouts alone. Require the same topology and single-symbol variation, then verify earliest arrival, relay activation, native receiver reaction and marker outcomes under every enabled-pair schedule. Expand the topology family rather than interpreting the limited G-057 negative result as an impossibility theorem.
