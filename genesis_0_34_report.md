# Genesis Scientific Report — G-034: Information-Path Mediation

**Research verdict: NEGATIVE for the proposed observed-output-wire mediation; POSITIVE for a scoped structural obstruction lemma.** Under the unchanged six interaction-combinator rewrites, the auxiliary-port wire of an unconsumed receiver is a passive terminal. Cutting that terminal cannot prevent a **different** gate's principal port from becoming free, provided all subsequent actions are native rewrites and the same rewrite scheduling rule depends on the available active pairs. This explains why the G-031–G-033 receiver-wire ablations consistently failed to suppress gate release. It does **not** prove all information-controlled computation impossible in Genesis.

## 1. The structural finding

**Scoped auxiliary-leaf lemma.** Fix a world `U` and a surviving, unconsumed gamma/delta receiver `r`, with auxiliary port `p=(r,1)` or `p=(r,2)`. Form a counterfactual `U'` by severing only the wire incident to `p`. Suppose the continuing experiment applies only original native interaction-combinator rewrites and does not consume `r`. Then:

1. At each matched step, `U` and `U'` have the same agent inventory, active principal–principal pairs, and available native rewrite rules.
2. Their graphs differ by **at most one passive edge**: the edge incident to `p` in the uncut graph. Its other endpoint is free in the cut graph; sometimes the edge disappears in both.
3. Therefore, if a principal port of another surviving gate is free in the uncut world after native processing, it is also free in the cut world. Severing the observed receiver auxiliary wire **cannot block gate release** under this definition.

**Proof sketch by induction over native rewrites.** Immediately after the cut, the worlds differ only by a single edge from an auxiliary receiver port `p` to some endpoint `q`. Neither that edge nor the now-free `q` can form a principal–principal active pair, since the other endpoint is an **auxiliary** port in the uncut world. Therefore the same active pairs are available. The next selected active pair cannot contain receiver `r`, by assumption. The native annihilation, commutation, or erasure rule operates by boundary-equivalence gluing on the same pair and same symbols in both worlds. Because the discrepant `p` is a single terminal boundary, it can be carried to another free endpoint, disappear, or remain connected; it cannot modify any *other* edge, introduce an active pair, or suppress one. The induction hypothesis is preserved. Since the only possible edge discrepancy touches `p`, an unrelated gate's free principal in the normal continuation cannot become occupied by the counterfactual cut.

This is a **scoped statement about the specified implementation and intervention**, not a universal theorem about all interaction-combinator implementations, all readout definitions, externally driven contact physics, or circuits in which the observed receiver is consumed and replaced. It is independent of the finite search counts below. A principal-port cut does not satisfy this lemma: the recorded negative control directly eliminates an active pair.

## 2. Randomized structural checks of all six founding rules

`g034_leaf_lemma.py` generated **8,000** reproducible random port graphs, 4,000 with the receiver principal free and 4,000 with the receiver principal initially connected to an auxiliary. Each pair of worlds differs only by the observed receiver-auxiliary wire. Native rewrites were applied in lockstep, checking **agent inventories, exact edge difference, active-pair identity, and principal-free monotonicity after every step**.

| Measure | Result |
| --- | ---: |
| Worlds passing all eligible invariance checks | **8,000/8,000** |
| Native rewrites inspected | **25,044** |
| Quiesced within the 18-rewrite horizon | 5,991 |
| Horizon-limited, valid prefixes only | 454 |
| Stopped before the receiver itself could be consumed | 1,555 |
| Distinct founding rewrite types observed | **6/6** |

Rule coverage: gamma–delta 8,820; delta–epsilon 4,653; gamma–epsilon 4,522; epsilon–epsilon 3,612; delta–delta 1,775; gamma–gamma 1,662. The 1,555 receiver-activation cases were **censored before** their receiver could be consumed and do not support claims beyond that point. The eight archived random-world histories replay both the uncut and host-cut continuations with independent state hashes.

This test suite corroborates the induction argument and checks edge cases involving commutation, erasure, annihilation, and preexisting receiver-principal attachments. The mathematical lemma rests on the proof, not on treating 8,000 finite samples as universal evidence.

## 3. Bounded G-034 mediation searches

All initial wire swaps below are **host-side design preparation before input contact**. No founding rewrite law was edited, and no circuit was reconstructed after a message.

| Experiment | Trials | Dormant valid | Distinct mutable outputs + common release | Both receiver-wire cuts block release |
| --- | ---: | ---: | ---: | ---: |
| Exhaustive one-swap neighborhood: G-031 reference | 272 | 194 | 0 | 0 |
| Exhaustive one-swap neighborhood: G-033 selected graph | 272 | 194 | 42 | 0 |
| Biased local multi-swap cohort, seed 34034 | 4,000 | 2,924 | 61 | 0 |
| Independent seed 34035 | 4,000 | 2,933 | 46 | 0 |
| **Total** | **8,544** | **6,245** | **149 attempt-level hits** | **0** |

The 42 one-swap successes have 42 distinct **labeled** initial graph hashes. The 61 and 46 multi-swap hits correspond to 16 and 15 different labeled hashes within their respective cohorts. These are not necessarily distinct under graph isomorphism; do not count repeated hashes as independent discoveries. The complete one-swap enumeration covers only the 17-wire starting graphs; the multi-swap search is deliberately biased and nonexhaustive.

All **107** qualifying multi-swap attempts retained release after cutting the observed receiver wire in both branches, not merely one branch. Their results match the scoped auxiliary-leaf lemma.

## 4. Time-local causality and robustness

To avoid misclassifying a wire whose relevance appears *later* than the first output change, G-034 separately tested the observed receiver-auxiliary cut at **every** post-readout-change / pre-release native state in ten archived graph configurations, covering **23** such checkpoints. All 23 continued to release the successor after that cut. Every checkpoint is identified by native step and state hash.

The selected G-033 graph was independently tested under **64 numeric node relabelings and 10 scheduler settings**, for **74/74 paired comparisons** or 148 individual arms. In those tested circumstances it retained distinct mutable outputs and common release, and severing the observed output did not block the gate. This does not prove schedule independence for arbitrary graphs.

The four baseline controlled histories (two starting graphs × two inputs) replay from the exact input preparation, through the first output change, into both uncut and cut continuations. Host contact and host ablation are distinguished in the archived protocol from `Universe.rewrite` events.

## 5. Interpretation and research correction

G-034 does **not** establish a reusable binary communication interface, decoder-dependent successor release, autonomous new gate synthesis, inheritance, intelligence, or life. In particular, **the previously proposed test — cut the readout wire of a surviving receiver and require the gate to remain locked — conflicts with the graph's native port semantics**, rather than merely being difficult to discover.

To demonstrate information-controlled renewal, a redesigned assay must intervene on an **internal, rewrite-active mediator** that actually carries the decoded distinction. A passive terminal readout may observe the state, but cannot itself be the required causal conduit while its receiver remains intact. An alternative architecture could permit the observer agent to be consumed and replaced, with an explicitly defined logical readout identity.

## 6. Reproduction and source integrity

```sh
python -m unittest -q test_g034
python g034_mediation.py verify --report g034_results.json
python g034_verify_package.py
```

The package verifier checks the founding `genesis_kernel.py` SHA-256 (`67ae1afcbac32ca8d6422c95c331dfda5bba367cda8d6d4cfd2b85b9cec1ace2`), all inherited Python byte hashes, the release file manifest, archived native/host event histories, and independently recomputed experimental results. The full inherited suite is in three groups in `README_G034.md`.

## 7. Next falsifiable question — G-035: Active-Carrier Information Mediation

Construct or search for a *post-decoding internal active carrier* whose connection or agent identity depends on the gamma/delta input, and whose removal **after the decoded distinction has been established** prevents the successor gate from opening in both branches. Use an observation method that does not require the protected receiver's auxiliary wire to be the active carrier. Require: same initial dormant graph, same native laws, controlled input contacts, paired interventions, negative controls, replay, and separately verified distinction/release. Then test two-message continuation only after the causal carrier exists.
