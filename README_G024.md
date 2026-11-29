# Genesis G-024 reproduction guide

This package builds **native, sequential gate exposure at one fixed spatial dock**. It leaves `genesis_kernel.py` unchanged and uses the original gamma/delta/epsilon interaction rules for *all* native transformations.

The experiment consists of a finite, engineered ladder with pairs of same-symbol annihilators. A pair of protective gamma agents blocks each future input gate until the preceding stage's ordinary annihilation unlocks it. All gates occupy the same idealized dock cell; the contact policy can connect an input packet **only when precisely one free principal port exists at that cell**. The contact policy does not choose a gate by stage number, type, or receiver-graph lookup.

## Reproduction

Use Python 3.10+; no external packages or network required.

```sh
python -m unittest -v test_g024
python -m unittest discover -q
python g024_renewal.py experiment
python g024_renewal.py archive
python g024_verify.py --full --manifest
```

The full report lives in `genesis_0_24_report.md`. Machine-readable numerical outcomes are in `g024_report.json`; hash-linked event histories are in `g024_archive.json`. `SOURCE_INTEGRITY_0_23.json` records the hashes of 76 inherited Python modules and `G024_FILE_MANIFEST.json` records the release checksums.

### Primary result

- Matching inputs complete seven through 96 rounds at the **same spatial dock** while the original receiver agent survives.
- Every nonterminal successful stage performs **three native annihilations**: packet/gate, stage/stage, protective cap/cap. The last stage performs two.
- Deleting either cap activation wire prevents the next inlet from being freed.
- Exhaustive mixed-word testing succeeds in **only four out of 512 trials**, exactly the preencoded words. The device is **not** a universal binary input interface.

### Interpretation

A fixed *spatial* input site is not a fixed *surviving node*. The external experimenter still creates and delivers loop-bearing packets. All future gates and all protective structures are prebuilt and finite. The result establishes **native renewal of input availability**, not native message generation, arbitrary-type decoding, self-repair, or indefinite communication.
