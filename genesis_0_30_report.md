# Genesis scientific report — G-030

**Objective:** Make a decoder's *decoded information* participate in the release of the next input gate. Both gamma and delta branches must open the same initially protected gate; the receiver must remain alive, the two outputs must differ, and a second message must be processed without external gate selection or resetting.

**Result: primary objective not achieved.** A more limited native mechanism was reproduced: input-branch-selective, decoder-internal-path-dependent gate release at the same idealized spatial dock. It does not depend on the receiver's actual decoded output connection.

## Core experimental facts

| Quantity | Result |
| --- | ---: |
| Exhaustively screened local two-tap graph designs | 797 |
| Designs where both inputs changed a surviving receiver to distinct, mutable tokens | 224 |
| Branch-selective protected-gate release designs | 2 |
| Designs releasing the same gate for both input types in that screen | 0 |
| Structured randomized helper-graph attempts | 25,000 |
| Eligible quiescent helper-graphs | 21,882 |
| Helper-graphs evaluated for both input types | 20,929 |
| Helper-graphs releasing the successor for at least one input | 1,877 |
| Helper-graphs releasing the successor for both input types | **0** |
| Selected witness node-ID comparisons | 64 / 64 passed |
| Selected witness rewrite-scheduler comparisons | 48 / 48 passed |
| Archived native rewrites | 28 / 28 replayed |

## The selected native mechanism

The G-027 retained witness indexed 2 has a surviving receiver and binary-distinguishable receiver states. G-030 inserts two gamma latch caps at the original decoder auxiliary positions `(6,1)` and `(11,1)` as an initial prebuilt graph. Their auxiliary connections protect a separate preexisting successor agent. The first external input packet is presented at the same declared spatial dock used by G-029; the host never directly edits the receiver or frees the successor.

Native gamma input produces a receiver output of `(delta, auxiliary 1)` and opens the successor through a gamma-gamma annihilation of the latch caps. Native delta input produces `(delta, auxiliary 2)` but leaves that same successor protected. All normal arms quiesce with the same receiver present and its observed port still connected through an auxiliary-to-auxiliary wire.

**Causal separations:** Removing the packet delivery connection prevents output change and gate release. Removing either cap's trigger connection prevents release. In contrast, removing the receiver's output wire does **not** prevent release. Therefore, it would be incorrect to call the latch *decoded-output-controlled*; it is only coupled to a branch-sensitive internal computation.

## Comparison to earlier evidence

G-029's common gamma-gamma carrier released the protected gate even in a control where the decoder delivery wire was cut. G-030 eliminates that independent release path for its selected construction, but it also introduces branch selectivity. It improves causal coupling of release to computation without satisfying the universal handoff objective.

## Preserved foundations

The original agent symbols and six rewrite rules in `genesis_kernel.py` are untouched, and all inherited source Python files from Seed 0.29 have been preserved byte for byte. The binary input packet, initial circuit, and spatial contact mechanism remain experimental interventions; there is no evidence of spontaneous autonomous regeneration, life or intelligence.

## Boundaries

The local survey is exhaustive **only within** the specified six retained witness graphs, auxiliary tap choices and receiver readout. The structured random search covers a restricted prebuilt 0–4 helper-agent family and not all possible graphs. Node numbers are not material identities across different rewrite branches; the selected successor is verified as one pre-existing agent in both branches. The zero-success counts are not impossibility proofs.

## Next research target

**G-031: Decoder-branch convergence.** Search for a native common release trigger reached after either distinct output, and require a *post-decoding* causal cut to block gate release in both branches. Only after that succeeds should the four two-message truth-table cases be evaluated.
