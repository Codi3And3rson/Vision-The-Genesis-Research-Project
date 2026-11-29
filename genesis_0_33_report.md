# Genesis Scientific Report — G-033: Two-Path Signal Factoring

**Objective:** Under the *unchanged* gamma/delta/epsilon interaction-combinator laws, identify an actual shared **decoded-information pathway** that controls release of the same protected successor after either input. Success requires that a suitable after-decoding cut on the decoded output pathway blocks release for **both** input symbols.

**Verdict: PARTIAL.** G-033 maps a common necessary latch junction, and finds one distinct 16-agent prewired graph in which both gamma and delta have **different, mutable** final receiver connections *and* release the same protected gate. **The observed decoded-output wire is not necessary for release** in either branch. The original G-033 objective of information-controlled renewal is **not demonstrated**.

## 1. Checkpointed causal mapping of the G-031 reference

The G-031 two-port witness is run from one dormant world with an externally prepared gamma or delta input packet. The original native rules run until the first observed change at receiver auxiliary port 2 (native rewrite 3 in both branches). At that checkpoint the experiment separately removes each existing wire, resumes the native laws, and records whether the same original successor gate opens.

| Branch | Wires at checkpoint | Individual cuts preventing release | Shared critical role-anchored connections |
| --- | ---: | ---: | --- |
| Gamma | 16 | **4** | `cap_a:0`, `cap_b:0` |
| Delta | 16 | **2** | `cap_a:0`, `cap_b:0` |

The complete 32 single-edge cut results, including state hashes and exact checkpoint states, are in `g033_results.json`. The source replay verifier reconstructs each checkpoint from the initial graph and replays every counterfactual continuation.

The receiver's observed output wire is **not among the critical cuts in either branch**. The two cap-principal connections are necessary, but their necessity proves *structural dependence*, **not** transfer of the decoded gamma/delta bit to the release mechanism.

## 2. Two-swap structural search, including independent holdout

Unlike G-032 (one initial wire swap), G-033 applies exactly **two host-prepared endpoint swaps** near the receiver/latch region, before any packet is received. The native rules, agent types, input protocol, and receiver identity remain unchanged. Two independent deterministic random sequences were used.

| Measurement | Seed 33033 | Holdout 33034 | Combined |
| --- | ---: | ---: | ---: |
| Two-swap attempts | 8,000 | 8,000 | **16,000** |
| Valid dormant candidate graphs | 4,206 | 4,264 | 8,470 |
| Both branches reach a post-output-change checkpoint | 1,940 | 1,980 | 3,920 |
| Both checkpoint continuations complete | 1,863 | 1,910 | 3,773 |
| Final outputs differ; receiver survives | 1,370 | 1,437 | 2,807 |
| Both inputs release the original protected gate | 333 | 372 | 705 |
| Both outputs distinct **and mutable**, with common release | 0 | **2** | **2 attempts** |
| Both branches require their observed output wire for gate release | 0 | 0 | **0** |

The two successful search attempts (indices **3647** and **4477** in the holdout) produce the **exact same initial graph hash**, `a5bb69e70dae372e752df0895883387cf8cbed3e369651f300e9564cae1a5397`. They are **one unique graph**, not two independent successes. All counted trials are biased, local perturbations of the same reference family, not independent organisms.

## 3. New mutable common-release witness

The selected graph has 16 original agents. A gamma packet and a delta packet produce different final receiver-port-2 tokens after native rewrites:

| Input | Receiver output at auxiliary port 2 | Output remains mutable | Same successor gate opens |
| --- | --- | --- | --- |
| Gamma | Linked to **delta auxiliary port 2** | Yes | Yes |
| Delta | Linked to **delta auxiliary port 1** | Yes | Yes |

This is a **port-index distinction**, not two different output agent symbols. It is observable in the graph without using node IDs, and it is narrower than decoding into separate gamma and delta output symbols. The decoder's receiver survives in both arms, and no input leaves the initial construction dormant.

**Robustness:** 64 numeric-ID relabelings and 10 scheduler choices (minimum, maximum, eight seeded random schedules) produce the same qualitative pair of distinct mutable outputs and common release: **74/74 paired comparisons**, or **148/148 individual functional arms**. These are finite checks; no universal scheduler-independence theorem is claimed.

**Critical failure:** In both branches, an explicitly labeled host ablation of the observed receiver output wire *after the first output change* still allows the protected successor to open. The output does not mediate release by the experiment's specified causal criterion.

## 4. Interpretation and limits

**Established:** A shared necessary latch can exist after two distinct decoder outcomes; a local prewired graph can preserve distinct mutable receiver connections while releasing the same protected gate after either input; the effect survives sampled relabelings and scheduling orders.

**Not established:** That the decoded output controls the common release; that the observed output wire is part of the necessary release pathway; arbitrary second messages; a reusable decoder; autonomous construction or operation; emergent intelligence or life.

The contact packet and all counterfactual cuts are **external laboratory actions**, not native rewrite rules. Neither rewiring search nor causal intervention changes the six founding physics laws. A negative result over 16,000 biased trials is **not a mathematical impossibility proof**.

## 5. Verification and reproduction

```sh
python -m unittest -q test_g033
python g033_factoring.py verify --report g033_results.json
python g033_verify_package.py
```

The verifier recomputes both 8,000-attempt cohorts and all 74 robustness pairs, replays two ordinary histories and **32 single-edge cut continuations** from hashes, and rechecks the selected graph's native output and output-wire ablation. The full inherited suite is run in three groups described in `README_G033.md`. The founding `genesis_kernel.py` hash remains `67ae1afcbac32ca8d6422c95c331dfda5bba367cda8d6d4cfd2b85b9cec1ace2`.

## 6. Next hypothesis — G-034

**Information-path mediation rather than event ordering.** For the selected 16-agent graph, identify a local intervention on the *information-bearing connection itself* that prevents common gate release while retaining a valid earlier decoder response. If the current topology has no such intervention, construct a decoder-to-latch transducer explicitly, with native rewrite provenance and precommitted tests. The two-message protocol must remain a subsequent milestone, not a substitute for proving mediation.
