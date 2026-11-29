# GENESIS G-013 — Finite Reservoir, Ambient Resource Flow, and Endurance

**Run date:** 2026-11-22  
**Status:** Executed; negative for continuous function and repeated functional repair.  
**Scientific classification:** Experimental *environmental physics* using the unchanged six interaction-combinator graph rewrites; not a demonstration of life, metabolism, or autonomous reproduction.

## Question

Can an ambient resource-flow process (rather than externally timed manual resource pulses) sustain native graph activity and a pre-defined input/output response in damaged computational structures, including after further disturbances?

## Pre-existing reference

The inherited G-007 seed 141 is a generated, not autonomously evolved, functional witness. Its test attaches gamma/delta/epsilon to a free input and observes whether a designated output disappears during a short independent assay. The four starting damage variants remove one initially critical component each. G-012 had found two rare finite-reservoir material-dependent functional responses but zero continuous native activity at all checkpoints; its held-out cohort produced zero strict functional restorations.

## Physics tested

The root `genesis_kernel.py` and all inherited source files are **unchanged**. G-013 adds `g013_flux.py`, a separate reservoir extension to the **G-012** physical model:

- A 3-site mobile resource ecology begins with 8 external elementary components.
- A *finite* reservoir holds 24 additional components. The environment evaluates an ID-independent hash of the initial physical microseed and epoch; when it meets the general flux condition (`hash % 3 == 0`), it releases one gamma, delta or epsilon component at a hashed site. The schedule is external to the graph and independent of its state. One simulated fuel unit is charged per release.
- The same G-012 diffusion and G-010 label-independent adjacent-component contact mechanisms apply. Per epoch, up to four of the six **original** graph-rewrite rules execute.
- Simulation reactor capacity: 96 graph agents; horizon: 48 epochs. Source stock is never replenished. The underlying interaction-combinator rewrites can change the number of graph nodes, so **no mass-conservation claim** is made for the graph itself. Consequently, this is **finite inflow**, not resource recycling, metabolic closure, or perpetual energy.
- The experimenter imposes two physical node removals at epochs 20 and 40. The target is chosen using physical port marks, not arbitrary node IDs; surviving inputs and outputs are excluded. These are external challenges, not actions by an inhabitant.
- Identical microseeds are compared across four arms: (1) ambient release, (2) no further release, (3) ambient release with contact disabled, and (4) the same total stock supplied at initialization instead of released over time.
- Every assay uses a separate copy of the live world and therefore does not consume the ongoing simulation state.
- Each apparent repair must be preceded by a **verified functional loss** due to the scheduled damage. Without such a loss, later function is not called recovery.

## Recorded results

Two cohorts were evaluated: 16 preselected *exploratory microseeds* (0–15) and 16 disjoint *holdout microseeds* (64–79), each with four damage variants. This yields 64 experimental conditions per cohort, **128 paired conditions** overall and **512 world runs** across four arms.

| Metric | Exploration | Holdout | Combined |
|---|---:|---:|---:|
| Conditions | 64 | 64 | **128** |
| World runs | 256 | 256 | **512** |
| Ambient components released | 988 | 1,020 | **2,008** |
| Native rewrites with ambient flow | 1,923 | 1,765 | **3,688** |
| Native rewrites without additional flow | 663 | 574 | **1,237** |
| Flow condition achieved more rewrites | 60 | 60 | **120** |
| Flow condition achieved more active epochs | 61 | 61 | **122** |
| Flow worlds retaining assay at final epoch | 0 | 0 | **0** |
| No-flow worlds retaining assay at final epoch | 1 | 0 | **1** |
| Flow worlds still containing native active pairs at final epoch | 3 | 1 | **4** |
| Verified functional losses caused by later scheduled damage | 0 | 0 | **0** |
| Recoveries following verified functional loss | 0 | 0 | **0** |
| Worlds with two demonstrated repair cycles | 0 | 0 | **0** |

**Timing control:** Front-loading the same 24 reserved elements produced **2,102 active epochs** across the 128 worlds, compared with **1,596 active epochs** under gradual inflow and **602** with no extra supply. Gradual inflow outperformed front-loading on this measure in only **32 of 128** cases. In this narrow experiment, gradual flow is not inherently better than having the material available immediately.

**Interpretation:** The ambient finite reservoir extends activity in many conditions, but it does **not** preserve the monitored function at final observation. There is no evidence for end-to-end functional self-maintenance, repair of lost function, a self-sustaining metabolic cycle, an organism, or heredity.

In particular, because **zero** scheduled damage events occurred while the reference function was demonstrably active, the present run does **not** provide an informative positive-or-negative test of actual repair after *observed functional loss*. Claiming that it disproves repair would be incorrect. Most tested structures were already disabled by the initial damage and many had lost their output by the time of the later injury.

In the four-arm comparison, the root rewrite rules are unchanged and the background source process is independent of the structures. Any additional work is externally driven. More rewrites do not by themselves indicate agency or maintenance. The four final-active graphs have not been shown to remain active indefinitely.

## Instrumentation and reproducibility

- `g013_flux.py`: deterministic finite source, controlled four-arm comparisons, functional-loss gate, event trace and replay.
- `g013_archive.py`: hash-chained SQLite event history and independent execution of logged transitions.
- `g013_exploration.json` and `g013_holdout.json`: per-condition results and aggregate summaries.
- `g013_witness.json`: complete state and 48-event trace of the selected *illustrative* damage-5, microseed-11 run, which is **not** a repair success.
- `g013_world.sqlite`: complete 49-event archive (initialization + 48 epochs).
- `test_g013.py`: 17 regression tests beyond the previous 161 tests.

The first attempt at archiving the witness exposed a **mutable-reference snapshot bug**: the initial event state retained a pointer to the eventual injury list. The snapshot implementation was corrected to copy the injury records before serialization, and the witness was regenerated and replay-verified. The underlying graph simulation outcomes did not change. An initial broad run exceeded the experiment execution budget, motivating the explicitly bounded 96-agent, 48-epoch experimental reactor. These implementation difficulties are not scientific results.

### Reproduction commands

```powershell
python -m unittest -q
python g013_flux.py verify
python g013_archive.py verify --db g013_world.sqlite
```

The full report verifier recomputes all 512 world trajectories; the SQLite verifier separately replays its illustrative 48-epoch world. Pure Python standard library; no GGUF models required.

## G-014 hypothesis

The limitation discovered is not simply insufficient resource supply. A continuous environment-driven source can sustain *activity* without preserving the monitored function. A true open-system maintenance test will require an explicit **resource throughput ledger**, a demonstrably functioning system *before* injury, repeated injury that actually destroys function, and restored function after a lawful response. A particularly informative next design would allow the substrate to transform or return spent material to an environmental stock by a general-purpose law rather than the experimenter continually creating new symbols. That would be **new experimental physics**, not something secretly present in the root laws.

No inference about consciousness, biological life or autonomous civilization follows from this experiment.
