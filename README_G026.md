# G-026 — Reproduction Guide

G-026 demonstrates **one-use** native binary decoding under the unchanged Genesis interaction-combinator kernel. It does not demonstrate a reusable input interface or autonomous communication.

## Run

```bash
python g026_decoder.py run
python g026_decoder.py verify
python -m unittest -v test_g026.py
```

`run` writes `g026_results.json` and prints the minimal decoder and 56-design survey summary. `verify` independently enumerates all 56 designs, replays all seven recorded experimental arms from their initial states, tests 64 node-ID relabelings, and checks min/max/random scheduling across 48 trials.

## Construction

The two-agent base graph is a delta receiver and delta gate joined at auxiliary-1. The packet is gamma or delta, with an otherwise identical delta helper attached at packet auxiliary-1. Packet principal attaches to the free gate principal. No rewrites occur before this attachment. Gamma produces a gamma-principal token at receiver auxiliary-1; delta produces a delta-principal token. The native rules are unmodified.

## Causal controls

The `g026_results.json` archive contains gamma, delta, no-input, no-contact-gamma, no-contact-delta, receiver-edge-cut-gamma, and receiver-edge-cut-delta histories. It records input events separately from native rewrite events, including hashes of each state. Both output variants are **principal-locked** after first reception.

## Scientific status

Minimal native two-symbol decoding: **PASS**. Reusable decoder and all 128 seven-bit words: **NOT DEMONSTRATED**. Do not equate the 12 working variations with 12 independent discovered inhabitants or with a universal input device.
