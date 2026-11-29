# Genesis G-029 — Branch-independent protected gate release

**Status:** The component-level branch-independent release objective is achieved in six retained G-027 decoder witnesses, while the complete two-message universal decoder objective remains **unmet**.

## Reproduce

From the extracted `genesis_seed_0_29` directory:

```sh
python g029_release.py verify-archive
python g029_release.py verify
python -m unittest -q test_g029
python -m unittest -q
python g029_verify_package.py
```

`verify` independently rebuilds the G-029 survey, robustness checks and full traced witness archive. `verify-archive` replays the saved native rewrites and verifies every state hash. `run` regenerates `g029_results.json` using the original source data. The complete inherited suite can require tens of seconds.

## Construction

The original binary decoder has a pre-existing gamma/delta *payload* node with a free principal port, and an initial decoder gate. G-029 adds five elementary gamma agents: a fixed spatial-dock head, a constant-symbol carrier, two identical protection caps, and a next-gate agent.

Prior to contact, the world is quiescent. The head alone exposes a principal at the dock; the next gate is physically assigned to the same dock but its principal is blocked by a cap auxiliary port. The payload is already wired to the carrier and has its externally chosen binary symbol. The experimenter joins the carrier and the single exposed head on their principals. This is the **only spatial contact** in the first message.

The gamma–gamma carrier/head annihilation crosses their auxiliary boundary wires. One crossing joins the original payload principal to the original decoder gate principal. The other crossing joins the two cap principals. The cap gamma–gamma annihilation then makes the *same pre-existing next gate* free regardless of the binary payload. The payload continues to be decoded by the untouched G-027 design.

The successor's graph identity is stable because the node exists in the original pre-contact graph in both branches; this is not an inference from coincident post-branch node numbers. Native rewriting never selects a gate by its number. Positions are an idealized lab environmental convention, not independent mobile spatial dynamics.

## Causal controls

- **No contact:** no rewrites, no decoded output, no next-gate release.
- **Sever release wire:** binary decoding remains, but the caps do not annihilate and next gate stays blocked.
- **Sever delivery wire:** the protection caps still annihilate and the next gate is released, but the binary payload no longer changes the receiver.
- **Second message:** all four GG/GD/DG/DD input words reach the same dock in the controlled follow-up experiment, using a new constant-symbol gamma carrier plus a looped gamma or delta payload. An additional predesignated *initially free* decoder-target principal is wired to the successor's auxiliary connection. This setup is a finite candidate family, not a complete search over all possible second-message logic.

Because the decode-cut control still releases the next gate, **the release is triggered by the common carrier, not conditional on successful decoding**. This is an essential limitation of the result.

## Results

- Six first-stage decoders, gamma/delta arms each: six of six preserve distinction, mutable receiver, and native release of the same pre-existing protected gate.
- Relabel checks: 192/192 conditions (both symbols checked per condition) with consistent outputs and release.
- Scheduler checks: 216/216 conditions (both symbols checked per condition) under min, max and random rewrite choices.
- 14 possible fixed downstream decoder targets tested, with 4 binary words each = **56** two-message runs; **zero** universal mutable two-message decoders.
- 11 downstream targets show no second receiver change in any word; three show changes in two of the four words, always failing the full four-word success conditions.
- 57 original-law rewrite steps in the archived histories (including repeated first-stage replays from the independent four-word second-message runs).

## Interpretation

This is a **branch-independent next-gate release mechanism**, composed with a one-use native binary decoder. It demonstrates that a single supplied packet may trigger type-sensitive decoding and type-independent release at the same fixed environmental dock, without changing the native laws or host-selecting the next gate. It does **not** demonstrate universal two-message decoding, causal dependence of release on successful decoding, indefinite renewal, autonomous packet generation, or independent mathematical life.

The next experiment should focus on coupling the two channels: ensure that the verified decoded output, rather than merely the common carrier's arrival, participates causally in unlocking the successor, and search a native receiver-update design compatible with both first-input branches.
