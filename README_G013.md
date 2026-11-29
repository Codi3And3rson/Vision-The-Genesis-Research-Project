# GENESIS Seed 0.13 — Finite Resource Inflow

G-013 is an environmental-physics experiment. It **does not modify** the original three gamma/delta/epsilon symbols or six interaction rewrites. It adds a limited, independent source of resource nodes to the G-012 spatial reactor.

## Results

128 paired starting conditions, 512 controlled runs, 48 epochs each. Ambient flow led to 3,688 native rewrites versus 1,237 without additional flow, but **no ambient-flow world retained the reference function at final observation, and no tested injury occurred while that function was verified as operating**. This is not self-maintenance or repair. Read `genesis_0_13_report.md` for the limitations and causal controls.

## Verification (Python 3.11+)

```powershell
python -m unittest -q
python g013_archive.py verify --db g013_world.sqlite
python g013_flux.py verify
```

`g013_flux.py verify` independently recomputes all four experimental arms in the two cohorts; it may take substantially longer than the other commands.

## Additional experiments

Use Python interactively to run a new world without replacing the archived data:

```python
from g013_flux import trial
result = trial(5, 101, epochs=48, reserve=24, interval=3)
print(result['metrics'])
print(result['repaired_after_loss'])
```

Or collect a fresh cohort with:

```python
from g013_flux import screen
result = screen(start=200, seeds=8, epochs=48)
print(result['summary'])
```

The first argument of `trial` selects the reference damage variant, while the second selects a physical microseed. The script never modifies existing experiment files when `trial` or `screen` is called directly.

Files: `g013_flux.py` (simulation/controls), `g013_archive.py` (SQLite independent replay), `g013_exploration.json`, `g013_holdout.json`, `g013_witness.json` and `g013_world.sqlite` (evidence), `test_g013.py` (new tests). All predecessor files are retained unchanged.
