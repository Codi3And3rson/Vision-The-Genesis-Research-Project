# Genesis G-027 — Mutable Native Binary Decoding

**Status:** Bounded one-input improvement demonstrated. **The predefined objective—one fixed spatial dock decoding all four two-message gamma/delta words while remaining ready—was not achieved.**

**Source:** Seed 0.26, unmodified founding six-rule `genesis_kernel.py`. All G-027 additions are experimental code and tests; no new native transformation rule is introduced.

## Research question and acceptance gates

G-026 demonstrated a gamma/delta native decoder but locked the observed receiver port after its first response. G-024 exposed the next preconstructed input gate at one fixed spatial location, but only for a preencoded message sequence. G-027 asks whether these two capabilities can be combined in one continuous world.

The **full** intended milestone is one fixed physical input location, all four words **gamma–gamma, gamma–delta, delta–gamma, delta–delta**, native distinguishable outputs after each message, one surviving receiver, a mutable output connection after the second input, and no experimental gate selection or rebuild between rounds.

As a **separate intermediate criterion**, we searched for a *one-use* decoder in which two otherwise identical inputs differ only in gamma versus delta symbol, both undergo native rewrites, both leave distinct final receiver-port tokens, and the identical receiving port remains auxiliary-to-auxiliary and therefore potentially changeable in both arms. This is necessary but not sufficient for the full objective.

## New bounded search: mutable one-use decoder

The search generated small random legal interaction nets, each with a delta receiver, a gamma or delta gate, and an externally prepared packet subgraph. The packet and the receiver/gate network were initially separate and quiescent. The packet's principal port was connected to a fixed gate principal port; this was the **only intercomponent contact**. For both alternatives the starting graph and wiring were identical; only the packet agent symbol differed.

Three deterministic, nonoverlapping cohorts were executed:

| RNG seed | Generated candidates | Eligible | Fully evaluated | Distinct, changed, **mutable** final decoder |
|---|---:|---:|---:|---:|
| 270027 (exploration) | 160,000 | 38,634 | 38,148 | 2 |
| 270028 (holdout A) | 100,000 | 23,831 | 23,490 | 1 |
| 270029 (holdout B) | 100,000 | 24,153 | 23,836 | 4 |
| **Total** | **360,000** | **86,618** | **85,474** | **7** |

The original quick screen momentarily counted a receiver that changed *during* rewriting but returned to its initial token by the end. That transient criterion was corrected before release. The table counts only **final-state output changes** in both input arms, in addition to surviving mutable receiver ports and distinct outputs. The results are deliberately not extrapolated into probabilities of life, intelligence, autonomous decoding, or arbitrary-message processing.

### Selected intrinsic-symbol witness

The selected exploration candidate is RNG seed **270027, attempt 156582**. It begins with ten agents, and its receiver is the same delta agent in both runs.

| Case | Receiver auxiliary-1 before | Receiver auxiliary-1 after | Native rewrites | Output port remains mutable? |
|---|---|---|---:|---|
| Gamma input | delta auxiliary-2 | **gamma auxiliary-2** | 3 | Yes |
| Delta input | delta auxiliary-2 | **delta auxiliary-1** | 6 | Yes |
| Gamma prepared, no contact | delta auxiliary-2 | delta auxiliary-2 | 0 | Unchanged |
| Delta prepared, no contact | delta auxiliary-2 | delta auxiliary-2 | 0 | Unchanged |
| Receiver edge cut, gamma | free | free | 3 | No output transmission |
| Receiver edge cut, delta | free | free | 6 | No output transmission |

The gamma and delta output tokens have **different native neighbor symbols**, not merely different graph hashes, scheduler states, or port positions. An external input preparation and an external principal-port contact are recorded separately from the native rewrites; the experiment does not manufacture outputs through a measurement function.

The selected candidate survived **64 relabelings under each of minimum-ID, maximum-ID and sampled-random scheduling**, totaling 192 paired gamma/delta checks. All six archived arms can be reconstructed from the recorded starting states, initial packet preparation/contact events, and individual native rewrites. These tests demonstrate that *the specific one-use witness* is not an artifact of numeric node IDs under the tested schedules.

## The second-message barrier remains

A mutable output connection does **not** guarantee the availability of a reusable input interface. The first gate may be consumed, and the next output-connected agent may itself be a poor destination for the next packet.

Two independent continuation controls were used:

**1. Receiver-relative follow-up contact (relaxed interface).** After the first input, a second packet was permitted to connect directly to the principal port of the agent currently connected to the receiving port. This is an *externally chosen destination*, weaker than the required fixed spatial dock. For the available one-use witness cases, simple loop or delta-helper packet variants sometimes changed the receiver again, but the four input words did not all retain a changeable and type-distinguishing output. This is evidence only for the specified packet structures.

**2. Exhaustive bounded three-agent follow-up packet topology.** For each of two exploration witnesses, enumerated 6,876 combinations of helper symbols and partial port matchings—**13,752 tested second-packet designs total**. The initial prefix was separately evaluated under both gamma and delta, and each possible second bit was applied to the evolving corresponding world. Of the second-packet designs, 6,048 were valid across all four words; 4,978 changed the receiver in all four cases, but **zero** retained a mutable observed receiver port in all four cases. The search is exhaustive *only within the declared three-agent packet family and receiver-relative contact policy*.

The G-024 fixed-dock baseline was also rerun for all two-message words against its four preencoded gate programs. Each preencoded program succeeded on precisely its own expected two-bit word, not all four.

These negative results **do not prove universal two-message decoding impossible** in the full interaction-combinator system. They show that the known finite annihilation-ladder and the bounded receiver-relative packet continuations do not yet deliver it.

## Controls and limitations

- The original gamma, delta and epsilon agent types and six native rewrite laws are preserved byte-for-byte.
- The initial packet symbol is set by the external experimenter; the laboratory also joins the packet principal to the fixed gate principal. No input is autonomously generated.
- The selected one-use decoder is **not** a fixed-dock two-message channel. The output remains mutable, but the circuit does not by itself expose or regenerate a second input interface.
- The two-symbol input truth table is observed passively by a host; the receiver does not autonomously interpret or store a message.
- Counts represent bounded searches in a deliberately narrow random graph distribution, not independent biological individuals or proof of generality.
- No autonomous reproduction, self-repair, intelligence, or computational life is demonstrated.

## Next hypothesis — G-028

Investigate *output-preserving handoff*: identify a native path that both (i) produces a distinguishable mutable gamma/delta readout and (ii) exposes the **same next gate** after either branch, at a fixed physical input dock. Test a two-message truth table before scaling to seven. Distinguish any prebuilt staged material from autonomously fabricated material, and do not silently add a repair routine or a new foundational law.

## Reproduction

From this release directory:

```bash
python -m unittest -q test_g027
python g027_decoder.py verify
python g027_decoder.py verify --full
python g027_sequence.py verify
python -m unittest -q
```

`--full` deterministically reruns the 360,000-candidate exploration and holdout cohorts. The full inherited suite can take significantly longer than the 25 targeted G-027 tests.
