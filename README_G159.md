# Genesis Seed 1.59 — G-159

Donor-bypass precursor synthesis and productive regeneration. Exact inverse strand lift, restricted closed small-root exclusion and native growth controls. No returning productive parent has been demonstrated.

## Quick reproduction

Extract this archive into a new directory. In PowerShell or a terminal in that directory:

```
python g159_verify_package.py
python g159_demo.py
python -m unittest test_g159
```

The demo and new test suite use Python's standard library. The demo replays a closed 30-agent graft through 10 native events: detached daughter of 12, grown remaining component of 30, exact population/species ledger but no parent isomorphism. Expected daughter recurrent ceiling 52; total observed peak 42. The full inherited regression suite may require its previously documented dependencies.

## Research reproduction

`python g159_search.py` repeats the fixed-ledger connected-root search (exhaustive for sizes 2 and 4, sampled larger roots).
`python g159_verify.py` independently repeats the native physical-donor search, including disconnected small roots. `physical(..., exact=True)` is an optional slower exact-ID variant. The stopped exact-ID log is retained only as partial evidence.
`python g159_controls.py` repeats the inherited strand and local fixture audit, plus total-size growth controls.
`python g159_ledger_controls.py` repeats exact species-ledger controls and one-cut embedding checks.
These scripts overwrite their generated evidence files; verify the package before running them and use a separate working copy for research regeneration.

See `genesis_1_59_report.md` for proofs, experimental scope, limitations and next objective. The unchanged founding kernel is `genesis_kernel.py`.
