# Genesis Seed 0.20 — G-020 reproduction guide

**Objective:** determine whether the unchanged three-agent, six-rule interaction-combinator kernel can support seven consecutive distinguishable messages at the same fixed receiver without its two auxiliary ports becoming permanently unusable.

**Result:** seven-response communication **not found** in the defined search. A stronger local result identifies the *only* original-law rewrite classes that can alter a surviving receiver's auxiliary connection while keeping it auxiliary-to-auxiliary: **gamma-gamma** and **delta-delta** annihilation. G-020 demonstrates these transformations in minimal constructed graph examples and audits them independently across generated graphs. It does not prove the absence of seven-response architectures.

## Reproduce locally

Python 3.11+ standard library; no third-party packages.

```powershell
python -m unittest -q
python g020_archive.py verify
python g020_verify.py verify
python g020_verify.py verify --full
python g020_verify.py verify --full --include-mutations
```

The last two commands recompute saved experimental outputs and may take longer. The plain verifier reruns the full native-law audit and witness archive but skips large search cohorts.

To produce your own disjoint screen without overwriting the archive:

```powershell
python g020_lab.py screen --start 92000 --n 256 --size 17 --out my_g020_screen.json
```

To independently explore alternative input strings:

```powershell
python g020_sequences.py --output my_g020_sequences.json
```

## Files

- `g020_lab.py`: fixed-receiver live input assay, nonabsorbing port-transition audit, original-rule mutations, disjoint screens.
- `g020_sequences.py`: bounded exhaustive gamma/delta/epsilon input-prefix search for four selected worlds. No failed prefix can be extended to a *consecutive* seven-round success.
- `g020_archive.py`: state-hash-linked event logs with independent native replay and alternative-input controls.
- `g020_verify.py`: independent numerical recomputation, kernel hash integrity, 62 inherited Python source hashes, package checksums.
- `test_g020.py`: regression tests of both same-symbol annihilation possibilities, gamma-delta absorption, replay tampering, node relabeling and no-direct-output-attachment.
- `g020_exploration_*.json`, `g020_holdout_*.json`: five nonoverlapping cohorts of 1,024 initially generated configurations each.
- `g020_mutation_*.json`: 7,000 attempted initial-graph mutations around each of the G-019 witnesses, using preserved founding laws.
- `g020_port_audit.json`: 1,024-world audit with 20,293 native rewrites.
- `g020_sequences.json`: 255 prefix trials over four selected worlds, not a survey of all possible input policies.
- `g020_archive.json`: three world histories, 67 actions (24 external input attachments, 43 native rewrites), counterfactuals, and ID relabel checks.

## Definition of success and limitations

A round starts with a quiescent world and attaches **one isolated** input agent to a unique nearest free gamma principal port. Equal-distance source candidates are resolved using the previously defined structural fingerprint; unresolved ties terminate the run. Then only the six unchanged native rewrites execute. A qualifying response requires an unchanged receiver observation at attachment time, a receiver-state change due to native rewrites, survival of the same receiver, and quiescence afterward. The target is **seven consecutive qualifying responses**, not seven unrelated rewrites. The receiver's two auxiliary connections are classified as `mutable_auxiliary`, `free`, or `absorbing_principal` after each pulse. A separate stronger goal would require at least one mutable connection remaining after the seventh round; no world here achieved even seven responses.

**Important:** choosing and injecting inputs is performed by an external research harness, not by the mathematical world. Likewise the initial configurations are provided by an inherited random generator, whose complete generation/receiver-selection pipeline is not claimed ID-independent. The new assay and chosen witnesses are separately tested against agent renumbering. No autonomous organism, cognition, self-maintenance, self-repair, or natural message generation is established.

This is a *negative bounded search* with a positive mathematical classification, not a claim that seven messages are impossible for all interaction nets.
