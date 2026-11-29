# Genesis Seed 0.14 — Functional Continuity and Candidate Recycling Physics

G-014 starts from a **verified functional reference**, injures it, and compares five controlled conditions, including a collection-only arm that **forbids re-release of collected material**. The unchanged kernel remains `genesis_kernel.py`. The added collector is a candidate environmental law, not a repair algorithm.

## Key result

Across **256 conditions** and **1,280 world runs**, every run began with a confirmed functional loss. Recycling-enabled worlds showed **one temporary restoration**, but it also occurred when recycled re-release was blocked; zero restorations were attributable to returned material, and zero persisted to the end. See `genesis_0_14_report.md`.

## Run and audit

```bash
python -m unittest -q
python g014_continuity.py verify
python g014_archive.py verify --db g014_world.sqlite
```

To regenerate the full evidence, use `python g014_continuity.py experiment` in a separate writable directory with the source files, since it overwrites the local G-014 JSON evidence. Single-run, side-effect-free API:

```python
from g014_continuity import trial
outcome = trial(1, 30, epochs=32)
print(outcome['checkpoints'])
```

`g014_world.sqlite` contains the complete independent hash-chained witness replay. Every initial injury is external and explicitly verified; later injury is conditional on current functionality and is not an autonomous behavior. The 80-unit ledger is finite **environmental energy**, not closed energy production. Assays run on snapshots, not successive actual inputs in the live graph.
