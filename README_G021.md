# Genesis Seed 0.21 — G-021 Reproduction Guide

**Scientific result:** an explicitly constructed alternating gamma–gamma/delta–delta annihilation ladder supports seven, twelve, thirty-two, sixty-four and ninety-six *native receiver-port symbol changes* with the same surviving receiver and auxiliary-to-auxiliary endpoint. This is **not seven independently encoded messages** and does not establish autonomous regeneration.

## Files

- `g021_cascades.py`: the mathematical construction, both activation protocols, readout, relabels, scheduler checks and causal controls. All native rewrites call the unchanged `genesis_kernel.Universe.rewrite`.
- `g021_report.json`: numerical measurements for seven ladder lengths and two starting symbols, for both protocols; negative controls; 256 relabel checks and 48 scheduler checks.
- `g021_archive.json`: four replayable world histories with a strict distinction between `native_rewrite` and `external_contact` events.
- `g021_verify.py`: independent replay and source integrity verification; optionally recomputes the complete numerical report.
- `test_g021.py`: unit tests for the new research code, preserved output port, broken-gate and isolated-agent controls, tampering detection, and unchanged-state behavior.
- `SOURCE_INTEGRITY_0_20.txt`: SHA-256 checksums for every inherited Seed 0.20 Python module.
- `g021_manifest.json`: SHA-256 inventory of the complete research package, excluding only the manifest itself and runtime-generated caches.
- `genesis_0_21_report.md`: methodology, observations, limitations and next open question.

## Execute on any Python 3.11+ system

No third-party packages required. All commands run from the extracted `genesis_seed_0_21` directory:

```powershell
python -m unittest -q
python g021_verify.py --full --manifest
python g021_cascades.py verify --out g021_archive.json
```

Regenerate a separate numerical report without altering the evidence file:

```powershell
python g021_cascades.py experiment --out my_g021_report.json
```

Or inspect/execute one configured ladder directly:

```python
from g021_cascades import run_ladder

# Seven native rewrites triggered from the single initially active pair:
result = run_ladder(7, mode='native', with_history=True)

# Seven LAB-CONNECTED principal-pair contacts, each followed by a native rewrite:
contact_result = run_ladder(7, mode='contact', with_history=True)

assert result['observable_changes'] == 7
assert result['remaining_mutable']
assert contact_result['external_contacts'] == 7
```

## Definitions that prevent misleading success claims

A **receiver change** is a change in the exact native `(peer symbol, peer port)` token of the *same* receiver's auxiliary port, observed **after** an original-law rewrite and not at the instant of external contact.

A **mutable receiver port** remains connected to another agent's auxiliary port, not to a principal port and not free. This topology is necessary but not sufficient for indefinite communication.

The **native** ladder begins with one already active pair; the seven transitions are generated from that prebuilt active circuit. The **contact** ladder begins quiescent and is activated by an external action joining an explicitly selected pair of pre-existing principal ports each round. Neither variant independently encodes seven supplied gamma/delta/epsilon input-agent messages. The experimental contact action is not part of the founding six rewrite rules.

A **fresh isolated-agent control** is also present. Its first interaction strands the output as free or principal-terminated, and it does not reproduce the contact-gated result. Finally, consuming two prebuilt nodes per stage is not resource regeneration or self-maintenance.
