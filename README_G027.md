# G-027 — Mutable Decoder, Two-Message Verification

**Research outcome:** A native gamma/delta decoder was found whose output remains **auxiliary-linked and mutable** after either first input. The stronger objective of all four two-message words at one fixed spatial dock was **not met**.

## Execute and reproduce

```bash
python g027_decoder.py run
python g027_decoder.py verify
python g027_decoder.py verify --full
python g027_sequence.py run
python g027_sequence.py verify
python -m unittest -q test_g027
python -m unittest -q
```

`g027_decoder.py run` writes `g027_results.json`, including all three deterministic search cohort summaries, retained candidates, selected ten-agent witness, both input alternatives, no-contact/edge-cut controls, initial/prepared/attached/final graph states, and per-step native replay traces. The selected witness is RNG seed `270027`, attempt index `156582`. Note that it comprises ten graph agents in total and is a prepared mathematical circuit, not an autonomous organism.

`g027_sequence.py run` writes `g027_sequence_results.json`, which includes the four binary-word controls, both exploration-witness three-agent second-packet enumeration reports, and the preencoded finite-ladder baseline. These tests use receiver-relative second contact **as an intentionally relaxed interface**. It is not a fixed spatial dock and does not satisfy the primary G-027 goal.

`python g027_decoder.py verify --full` reruns all **360,000 generated configurations** and compares results exactly. You need not do this to accept the completed local laboratory analysis; it is provided for optional independent verification.

## Scientific scope

- **Positive:** distinct intrinsic gamma/delta output tokens, native computation, one unchanged surviving receiver, mutable observed receiver port after either input, causal no-contact and cut controls, and sampled scheduler/relabel robustness.
- **Negative:** no all-four-word two-message decoder from the tested finite ladders or receiver-relative packet families. No autonomous gate regeneration, independent messaging, or self-maintenance.
- **Unmodified:** `genesis_kernel.py` and the inherited Genesis sources. All new experiments are separate scripts.

Read `genesis_0_27_report.md` for the exact criteria, cohort totals, limitations, and the next falsifiable hypothesis.
