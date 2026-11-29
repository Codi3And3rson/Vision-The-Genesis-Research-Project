# Genesis Seed 0.12 — Autonomous Resource Ecology

This package includes all Genesis source, tests, and archived evidence from Seed 0.11 plus the new Seed 0.12 research experiment.

## Why this experiment exists

Seed 0.11 demonstrated finite short-lived computation when an experimenter injected fresh resource symbols. Seed 0.12 removes *timed* resource injections: a finite initial population of elementary symbols is allowed to wander and interact through general rules. The root six graph-rewrite laws are unchanged. The extended contact/diffusion world is a **separate experimental physics**.

No neural models, animals, organisms, brains, or autonomous agents are included. A rule-driven world is not itself evidence that something is alive.

## Quick verification

From inside the extracted `genesis_seed_0_12` directory:

```powershell
python -m unittest -q
python g012_verify.py verify
```

The verifier takes longer than the tests because it independently recomputes 512 four-arm paired experiments, material ablations, sensitivity tests, and all eight historical world archives.

## Independent experiment

```powershell
python genesis_ecology.py experiment --seeds 32 --start 200 --cycles 24 --resources 8 --report independent_ecology.json --db independent_ecology.sqlite
python genesis_ecology.py verify --report independent_ecology.json --db independent_ecology.sqlite
```

The second verifier independently reruns the search. Change both filenames for a new run; the scripts refuse to overwrite existing research data.

## Essential files

- `genesis_ecology.py`: environmental simulator, four-arm search, and hash-chained archive.
- `g012_verify.py`: complete independent source/reports/results verifier, resource ablation and node-ID invariance checks.
- `test_g012.py`: new regression tests.
- `genesis_0_12_report.md`: experiment design, measurements, interpretation, and limitations.
- `ecology_exploration.json`, `ecology_holdout.json`: compact search evidence and per-row digests.
- `ecology_validation.json`, `ecology_sensitivity.json`: candidate-level controlled validations.
- `ecology_sources.json`: checksums for preserved root and predecessor sources.
- `ecology_world.sqlite`: eight replayable experimental/control worlds.

## What to conclude

Two selected conditions recover a **latent, copy-probed** three-symbol input/output function after encountering preloaded mobile resources; the result needs resource-derived material, but no case demonstrates persistent native activity at the later observation checkpoints. The unused-seed holdout has zero qualifying restorations. This is not autonomous repair, metabolism, self-replication, or the emergence of life.
