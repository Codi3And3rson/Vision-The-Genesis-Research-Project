# Genesis G-030 — Decoder-path-dependent gate release

**Status:** A branch-selective, packet-path-dependent native release is demonstrated. The complete decoder-output-dependent, branch-independent, two-message communication objective is **NOT achieved**.

## Reproduce

Run these commands inside the extracted `genesis_seed_0_30` folder:

```sh
python -m unittest -q test_g030
python g030_coupling.py verify-archive
python g030_coupling.py verify
python g030_verify_package.py
python -m unittest -q
```

The full G-030 verifier independently recomputes the 797-design local survey, the 25,000-attempt deterministic helper search, the robustness table, and the native-rewrite histories. The full inherited test suite is the longest-running check.

## Experimental construction

Starting from G-029's idealized *fixed spatial dock*, the head and common carrier remain identical and the packet is externally chosen as gamma or delta. Unlike G-029, the two gamma latch-cap principals are **not** connected to the common carrier's annihilation boundaries. Instead they connect to two specified auxiliary positions in the G-027 decoder's prebuilt graph. If those positions already have wires, those wires are replaced **before** the first input. This is a distinct initial circuit, not a repair or rewiring performed by the experimenter after observing an input.

The successor is initially protected: its principal is connected to the auxiliary port of a latch cap. If both caps meet on principal ports and annihilate under the original gamma-gamma rule, the successor becomes free at the existing dock. No host code directly frees the successor.

Selected witness: G-027 retained decoder index 2, with pre-contact cap taps `(6,1)` and `(11,1)` in the original (pre-relabeling) node coordinates.

| Input/ablation | Decoded receiver observation | Successor released? | Meaning |
| --- | --- | --- | --- |
| Gamma | delta, peer auxiliary 1 | Yes | One native packet-triggered release |
| Delta | delta, peer auxiliary 2 | No | Branch-sensitive failure; gate remains protected |
| No contact | original gamma, peer auxiliary 2 | No | No native activity |
| Gamma, packet-delivery wire severed | unchanged original output | No | Release requires the packet's active decoder path |
| Gamma, receiver-output wire severed | free receiver output | **Yes** | Release does **not** require the observed receiver connection |
| Gamma, either latch tap severed | decoder can still change | No | Both latch wires are causally required for release |

The receiver readout distinguishes the two symbols by **peer auxiliary port index**, not by intrinsic peer symbol (both decoded peers are delta). Both ports remain mutable when the normal gamma and delta arms are run.

The readout-cut control is a decisive negative control for G-030's full hypothesis. **This circuit depends on native computation inside the decoder path, but does not demonstrate that information at the decoded receiver controls renewal.** No two-message universal decoder or autonomous construction is claimed.

## Search scopes

- **Exhaustive bounded pair-tap survey:** 797 ordered-by-combination placements of two latch-cap principals on decoder auxiliary ports, across six retained G-027 witnesses, excluding the directly observed receiver port. In 224 placements both first inputs changed a surviving receiver to distinct mutable tokens. Only 2 yielded branch-selective release, and 0 released the same successor in both decoded branches.
- **Structured randomized helper search:** 25,000 deterministic attempts (seed 30030) with zero to four prebuilt auxiliary agents, up to four extra lawful pre-contact wires, and paired gamma caps. 21,882 attempts produced eligible quiescent designs; 20,929 evaluated for both symbols; 1,877 released a successor in at least one branch; **zero** released in both. These structured generators are not a uniform sample of all mathematical graphs.
- **Scheduler and renaming checks:** the selected two-branch outcomes survived 64 of 64 sampled ID-relabel comparisons and 48 of 48 scheduler comparisons (minimum, maximum, sampled random).

Negative results apply only to the declared design families, sizes, resource budgets, and observation protocol. They do not prove a mathematical impossibility.

## Replay and integrity

`g030_results.json` contains seven full experiment arms with initial/prepared/attached/final graph states, separately labeled native rewrites, state hashes, dock hashes and receiver tokens. `g030_coupling.py verify-archive` reconstructs each history from the original code rather than trusting recorded outputs. `g030_verify_package.py` verifies all packaged file hashes, all inherited Python-file hashes, and the unchanged founding kernel.

## Research interpretation

G-029 showed that packet decoding and release can coexist but release was performed by a common carrier even when the decoder was severed. G-030 can make release depend on a decoder-internal packet pathway, but the only qualifying examples in its bounded survey release for one symbol and not the other, and a severed receiver-output connection still permits release. Thus we have **not** yet established information-dependent *renewal*.

A follow-on G-031 should investigate convergent, branch-symmetric release triggers that emerge after both different decoding paths. A verified success would require a single preexisting protected successor to be freed by either input, distinct mutable output tokens, and a causal ablation of a true post-decoding signal connection that prevents release in both branches. Only after that should the second binary input and all four two-message words be tested.
