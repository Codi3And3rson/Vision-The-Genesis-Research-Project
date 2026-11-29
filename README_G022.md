# Genesis Seed 0.22 — G-022 Reproduction Guide

**Purpose:** reproduce an input-gated, finite interaction-combinator circuit using unchanged native rewrite laws. This is **not** an autonomous general communication system.

## What is genuinely new

G-021's contact experiment connected two *pre-existing internal principal ports* to trigger each stage. G-022 instead injects a **separate one-agent input packet** whose two auxiliary ports are connected into a loop, and connects its principal port to an exposed gate principal. A native, same-symbol annihilation at the input gate creates the internal principal-to-principal connection. A second native annihilation changes the same receiver's auxiliary port.

This distinction is explicit in the archive: `external_packet` events create and attach the packet, while `native_rewrite` events enact both local transformations. No externally joined internal principal-port pairs are used during the trials.

## Files

- `g022_packets.py` — construction, injection protocol, readout, negative controls, relabeling and scheduler checks, local history replay and experiment specification
- `g022_report.json` — 24 built circuits, 14 stage-specific control panels, 256 numerical-ID relabel checks, 48 scheduling checks, and failure examples
- `g022_archive.json` — four hash-linked native-law event histories (38 input packets, 76 native rewrites)
- `g022_verify.py` — independent event replay and source/manifest/recomputation audit
- `test_g022.py` — 30 new tests, added to 357 inherited tests
- `genesis_0_22_report.md` — methodology, results, and limitations
- `SOURCE_INTEGRITY_0_21.txt` — SHA-256 hashes of 70 inherited Python files
- `g022_manifest.json` — complete package-file hashes excluding this manifest itself

## Reproduce

From the extracted package directory, using Python 3.11 or later and no third-party dependencies:

```powershell
python -m unittest -q
python g022_verify.py --full --manifest
python g022_packets.py verify --out g022_archive.json
```

Optional independent output file:

```powershell
python g022_packets.py experiment --out independent_g022_report.json
```

Python API:

```python
from g022_packets import run, counterfactual_controls

witness = run(stages=8, rounds=7, pattern='alternating')
assert witness['external_packets'] == 7
assert witness['native_rewrites'] == 14
assert witness['receiver_changes'] == 7
assert witness['receiver_mutable']
assert witness['future_gate_ready']

controls = counterfactual_controls()
assert controls['all_pass']
```

## Acceptance and non-acceptance

**Accepted:** independently added, pre-looped gamma/delta packet agents activate matched gates; seven consecutive receiver changes occur in the same world; output retains a mutable auxiliary edge; the next stage remains input-ready; no internal contacts are manually attached; all native steps obey the six founding rewrite rules.

**Not accepted:** arbitrary gamma/delta/epsilon message sequences; a persistent single input socket; the receiver producing messages autonomously; creation/replenishment of spent stage material; self-repair; independent computational inhabitants.

Input messages are **externally assembled and addressed**, and the tested finite circuits are hand-constructed. The results are demonstrations of expressivity, not emergence of life.
