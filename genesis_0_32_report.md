# Genesis Scientific Report — G-032

**Objective:** Discover a shared **post-decoding signal junction** in the original interaction-combinator universe, such that both gamma and delta produce distinguishable receiver outputs and gate renewal is *causally dependent on a decoded-output pathway*.

**Final verdict: PARTIAL — post-output-change release junction demonstrated; decoded-output-controlled release NOT demonstrated.** The difference is established by time-localized interventions, not inferred from event order.

## 1. Direct native-law witness

G-031's two-port witness (G-027 reference decoder 4, original latch taps `(2,2)` and `(3,2)`, gamma/delta cap symbols) starts dormant. The external test harness prepares either gamma or delta, then makes a single connection at a declared spatial dock. The only ensuing transformations are the founding six native rules.

The same original receiver survives. Its second auxiliary port first changes on native step **3** in both branches. The same original `cap_b` agent participates in an active principal-to-principal pair *after* that first observed change and *before* successor release. The successor opens at native step **6** for gamma and **5** for delta with no intervention.

| Time-localized intervention | Gamma: successor released? | Delta: successor released? |
| --- | --- | --- |
| None (intact control) | Yes | Yes |
| Sever `cap_b` principal active-pair connection after first output change | **No** | **No** |
| Sever observed receiver-port-2 connection at the equivalent stage | **Yes** | **Yes** |
| Sever `cap_a` principal connection at the equivalent stage | **No** | **No** |

The cuts are host-performed counterfactual interventions, separately tagged `host_ablation`; they are NOT transformations permitted to an inhabitant. The initial graph, packet preparation, and contact are otherwise identical within each intervention group. All 16 archived histories (two reference designs × two input symbols × four intervention arms) replay their exact native rewrite sequence and all host interventions through SHA-256 state hashes.

The second reference common-release design has no observed port-2 change before release. No valid time-localized post-output-change intervention window exists under that readout. It is preserved as a negative comparator, not silently interpreted as a successful causal case.

**Interpretation:** The `cap_b` junction is **necessary for release after the first observed decoder response**. The observed output connection itself is **not necessary**. This is a post-output-change release dependency, **not** proof that a decoded information token has caused renewal.

## 2. Robustness and order of events

The selected witness was run through 48 numerical-ID relabelings for each input (96 paired arms) and min/max plus eight deterministic random scheduling choices for each input (20 arms). The post-output-change/pre-release junction window appeared in all **116/116** tested arms. In every tested arm, the cap-b cut prevented release while the receiver-output cut did not.

This is a finite set of tests. These sampled schedules and relabelings do not prove scheduling independence for every possible valid interaction history.

## 3. Bounded graft search

A separate experiment made **one pre-contact wire-endpoint swap** near the original receiver or protected-latch neighborhood. The objective was to find a structure in which both inputs distinguish receiver outputs and **cutting the actual output pathway after it changes prevents successor release in both branches**. Original agent symbols, active physics and input protocol were preserved. Only the experimental *initial wiring* varied.

Two independent deterministic random seeds (32032 and 32033) screened **2,400 attempts each**:

| Outcome | Search 32032 | Holdout 32033 | Combined |
| --- | ---: | ---: | ---: |
| Graph swaps attempted | 2,400 | 2,400 | **4,800** |
| Valid dormant candidates | 1,762 | 1,766 | 3,528 |
| Completed gamma/delta paired arms | 1,681 | 1,683 | 3,364 |
| Distinguishable final output tokens | 399 | 461 | 860 |
| Both inputs release the same successor | 366 | 377 | 743 |
| Different outputs, valid post-output-change intervention window, common release | 124 | 148 | **272** |
| `cap_b` junction necessary in both input branches among the 272 | 124 | 148 | **272** |
| Output-wire ablation prevents release in both branches | 0 | 0 | **0** |
| Distinct *mutable* final outputs, irrespective of release | 11 | 12 | 23 |
| Distinct mutable outputs AND common release | 0 | 0 | **0** |

The 4,800 attempts are not 4,800 independent mathematical organisms; the candidates are local modifications of two established witness families, and graph variants can repeat. The negative outcome is **strictly limited** to the one-swap construction family and the declared interventions. No claim of mathematical impossibility is justified.

## 4. Scientific status

**Demonstrated:** A post-output-change native active-pair junction can be necessary for releasing the same protected successor after either input; output and gate release coexist; the current test exhibits consistent causal outcomes under sampled scheduling/relabeling.

**Not demonstrated:** Dependence of release on the decoded receiver output; distinct mutable output together with branch-independent release in the tested local variants; all four two-message gamma/delta words; autonomous signal routing, repair, regeneration or intelligence.

The founding `genesis_kernel.py` SHA-256 is `67ae1afcbac32ca8d6422c95c331dfda5bba367cda8d6d4cfd2b85b9cec1ace2`, exactly as in G-031. All inherited Python files are unchanged.

## 5. Reproduce

```sh
python -m unittest -q test_g032
python g032_junction.py verify --report g032_results.json
python g032_verify_package.py
```

The verifier rebuilds both 2,400-attempt search cohorts, recomputes the robustness trials and interventions, and independently replays all hash-linked histories. `README_G032.md` gives the inherited full-suite grouping and archive rules.

## 6. Next research hypothesis — G-033

Study **two-path signal factoring**. A decoded gamma/delta output must enter a shared mutable signal junction that (a) retains a distinguishable, independently observable state and (b) is necessary for release **after** decoding. Search for an actual common native *causal path* from both decoded branches, not a parallel latch whose release happens later. Only after a proven dependent release should seven-message input reuse be claimed.
