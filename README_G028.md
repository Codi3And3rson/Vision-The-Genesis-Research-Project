# G-028 Reproduction Guide — Output-Preserving Handoff

**Status: negative for the intended all-four-word two-message handoff.** This package includes the entire preceding Genesis source chain unchanged, plus G-028 search, executable tests, detailed traces, and a science report.

## Run and verify

```bash
python g028_handoff.py verify-archive
python -m unittest -q test_g028
python g028_handoff.py verify
python -m unittest -q
python g028_verify_package.py
```

`verify-archive` checks source states and hashes for selected G-027 decoder histories and G-028 second-message examples. `verify` independently reruns **103,140** packet/gate designs and compares every cohort count and witness. `run` regenerates `g028_results.json` deterministically. The entire inherited suite takes longer than the new 21-test G-028 suite.

## Experimental protocol

1. Reuse six retained G-027 first-stage gamma/delta decoder witnesses. Keep the original receiver and first-gate geometry unchanged.
2. After each first input, find persistent native agents with free principals in *both* branches and the same symbol. Designate each fixed second gate **once** for both branches.
3. Enumerate helper/neutral symbols and partial wiring matches for the second three-agent packet. The packet's principal meets the fixed second gate, with the *same packet topology* for all four gamma/delta words.
4. Drain only original-law active pairs. Check whether the receiving auxiliary port changes, keeps the same receiver alive, stays mutable, and distinguishes the second symbol for both prefixes.
5. Record invalid/unsuccessful designs, and replay selected controls. A numeric-only newly created gate is retained as a diagnostic **without** treating a matching ID as physical identity.

The second-stage gate is a relaxed lab interface; it is not a rebuilt or regenerated native dock. This distinction is essential to interpreting a negative or positive result.

## Main outcome

14 persistent candidate gates × 6,876 packet designs = **96,264** cases. One additional non-persistent-ID candidate contributes 6,876 more. No persistent-gate design changes the receiver in all four words while keeping it mutable. No candidate meets the stated universal handoff criterion.

See `genesis_0_28_report.md` for full counts, proof of the free-principal invariant, scope limitations, and the proposed next experiment.
