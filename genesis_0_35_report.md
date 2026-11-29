# Genesis Scientific Report — G-035: Active-Carrier Information Mediation

**Verdict:** Positive for a precisely bounded **post-decoding, branch-dependent, rewrite-active causal carrier**. Negative for the stronger claim that decoded bit semantics selectively authorize gate release. The core constructive graph was already archived in G-033. G-035 contributes a causal assay of its internal carrier, replayable interventions, two additional design-search cohorts, and explicit scheduler sensitivity. The original six graph-rewrite laws are unchanged.

## 1. Why G-034 required a different experiment

G-034 proved a scoped passive-auxiliary-leaf lemma: as long as an observed receiver survives without principal interaction, cutting one of its auxiliary connections cannot alter native principal–principal interactions elsewhere. G-031–G-034 therefore could not establish controlled release by repeatedly cutting the readout wire. G-035 instead observes the receiver passively while testing a **separate internal carrier that actually participates in principal-pair rewriting**.

## 2. Selected witness and causal sequence

The same 16-agent dormant G-033 witness is used for both symbols. The host prepares the payload symbol and connects its packet at the inherited spatial dock, after which only original-law rewrites run. The receiver is a surviving delta agent; its port 2 is the passive readout. Gamma and delta cause different computations, which at the earliest changed-output checkpoint produce these states:

| Variable | Gamma | Delta |
|---|---|---|
| Native rewrites before first changed output | 3 | 4 |
| Changed receiver output | delta, auxiliary port 2 | delta, auxiliary port 1 |
| Same original successor gate | still protected | still protected |
| Gate-connected internal carrier | new delta agent, via carrier aux 2 | new delta agent, via carrier aux 1 |
| Carrier's active principal partner | original delta node 11 | original delta node 15 |
| Release rule under native continuation | delta–delta annihilation | delta–delta annihilation |
| Native rewrites after checkpoint | 2 | 1 |

The branch-local carrier happens to be numbered `17` in both default traces. **This is a reused allocator ID, not evidence of cross-branch physical identity.** Its true provenance differs: in gamma the gamma–delta commutation of `[2,10]` generates the carrier; in delta the gamma–delta commutation of `[11,14]` generates the carrier. G-035 identifies the carrier by its current *graph relation to the gate*, not by number.

## 3. Controlled post-decoding interventions

The same archived checkpoint is restored for each intervention, which is explicitly labeled a **HOST** action before the only-native continuation.

| Intervention at post-decoding checkpoint | Gamma: successor released? | Delta: successor released? | Interpretation |
|---|---|---|---|
| No intervention | Yes | Yes | Native carrier-consuming reaction opens gate |
| Sever the carrier's active principal edge | **No** | **No** | Active rewrite pathway necessary in both branches |
| Sever receiver's observed auxiliary wire | Yes | Yes | Passive readout is not a causal carrier |
| Flip carrier symbol delta to gamma | **No** | **No** | Native matching-pair rule and carrier agent type matter |
| Flip active partner symbol delta to gamma | **No** | **No** | Pair compatibility matters |
| Flip receiver's own delta symbol to gamma | Yes | Yes | Passive observer's type not necessary for release |
| Exchange carrier auxiliary wires 1 and 2 | **No** | Yes | Geometry matters differently between branches |

Note that a host cut does not itself cause a native release or constitute lawful Genesis computation. Each ablation is a counterfactual experiment. The successor-release success condition is a surviving original gate with its principal port free; external disconnection of that gate is not credited as release. The 14 controlled histories contain both packet preparation/contact and any cuts/edits, plus exact post-step native hashes and replay.

**Scientific interpretation:** This is evidence of the **structural mediation** of release by an active carrier that is downstream of input-dependent computation. It does *not* establish that gamma versus delta acts as a semantic authorization signal deciding whether the next gate opens, since the unmodified release result is "yes" for both symbols.

## 4. Controlled design searches

G-035 generated two separate random-but-reproducible cohorts, each 3,000 precontact local wire-swap configurations selected among two inherited dormant starting graphs. The same initial graph is used for gamma and delta in each paired trial; no per-symbol design changes are permitted. Every qualifying design must pass: distinct final receiver readouts; surviving receiver with mutable output; both branches releasing the same successor; active carrier gate-linked by auxiliary port at the postdecoding checkpoint; severing that carrier's principal edge blocks release in both branches; cutting the passive receiver output does not block release; and the carrier is consumed by the release rewrite. The carrier's symbolic topology must also differ between the two input branches.

| Measure | Seed 35035 | Seed 35036 | Total |
|---|---:|---:|---:|
| Generated attempts | 3,000 | 3,000 | **6,000** |
| Valid dormant designs | 2,146 | 2,181 | 4,327 |
| Both branches have qualifying gate-connected active carrier | 142 | 164 | 306 |
| Operational mediation hits (attempt-level) | 39 | 39 | **78** |
| Distinct labeled positive graphs **within cohort** | 15 | 14 | not asserted globally distinct |
| Invalid simulation/error cases among dormant designs | 24 | 11 | 35 |

The 78 attempts are not 78 independent discoveries; repeated attempts yield identical labeled graphs and different labeled graphs can be isomorphic. These findings are **not** evidence of spontaneous generation, autonomous life, or a universal property of interaction combinators.

## 5. Schedule and relabel sensitivity

The selected witness was probed under 64 node-ID relabels, two ordered schedulers, and 12 seeded randomized scheduling conditions, **78 paired conditions** total. The complete stronger operational claim held in **21** conditions. It did not hold in **57**, commonly because the earliest changed receiver readout was already past the point where the gate-linked active-carrier cut could be performed. This limited window matters: a native gate-release event can precede the observational checkpoint under a different rewrite order. This does not negate the selected default-order causal finding, but prevents a schedule-independent G-035 claim.

Full numerical recomputation is deterministic; the final evidence archive includes representative failure conditions.

## 6. Source authenticity and independent replay

- Founding kernel SHA-256: `67ae1afcbac32ca8d6422c95c331dfda5bba367cda8d6d4cfd2b85b9cec1ace2`.
- The **111 inherited Python files** (all present in Seed 0.34) remain byte-for-byte unchanged.
- `g035_active_carrier.py` contains topology-relative carrier detection, native continuations, host controls, reproducible search and full evidence recomputation.
- `g035_results.json` archives 14 controlled histories, native step hashes, branch-local carrier provenance, search statistics, and scheduling exceptions.
- `test_g035.py`, `g035_verify_package.py`, `SOURCE_INTEGRITY_0_34.json`, `G035_FILE_MANIFEST.json` and `README_G035.md` provide independent tests and checksums.

Reproduce from a clean ZIP extraction:

```sh
python -m unittest -q test_g035
python g035_active_carrier.py verify --report g035_results.json --full
python g035_verify_package.py --full
```

## 7. G-036: Active Information-Controlled Branch Selection

G-035 provides an active causal carrier whose topology differs by input, but **both input branches still release the same gate**. The next falsifiable milestone is not another auxiliary receiver-wire cut. It is a *causally bit-selective native operation*: from the same dormant initial graph and contact, gamma and delta must produce distinct **internal gate-target states**, or selectively open/lock designated successors through their own native rewrites, with counterfactual proof that altering the active information-bearing connection changes that choice. Only then should Genesis attempt the full GG/GD/DG/DD second-message assay. No change to the six founding rules is permitted.
