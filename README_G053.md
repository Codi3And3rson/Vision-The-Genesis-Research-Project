# Genesis Seed 0.53 — G-053 Receiver-Observation Normalization

## Finding and limits

**Partial success, not physical message normalization.** A nine-agent
native-only baseline computes G-050 NAND and yields the **same exact receiver
port observation** even if an experimenter removes the incoming carrier's two
sender-side auxiliary connections immediately before the receiver interaction.
The removal is a **host counterfactual**; the unmodified baseline never
removes those connections. Two independently initialized receiver variants A
and B pass all four binary cases.

The gamma readout is a **pre-existing gamma marker at auxiliary port 2**;
the delta readout points to a **native-created delta principal**. Thus the
terminal port has a consistent *observable symbol* but the physical carrier
interfaces are **not uniform, detached, or proven composable**. Other sender
contexts can also break the equality. No claim of native XOR, open-ended
computation, autonomously self-normalizing packets, or full module isolation.

## Run experiments

From this extracted directory with Python 3:

```bash
python g053_normalizer.py
python g053_receiver_screen.py
python g053_export_tables.py
python -m unittest -q test_g053
python g053_verify_package.py --full
```

Full recomputation is deterministic. The founding `genesis_kernel.py` is
unchanged; computation uses `Universe.rewrite` alone. The bounded screen checks
2,112 parameterized cases in **one limited receiver family**.

## Included G-053 files

- `g053_normalizer.py` — nine-agent worlds, native rewrite trace, two explicitly
  distinguished host-disconnect counterfactuals, schedules, relabelings,
  sender-context perturbations and no-trigger controls.
- `g053_receiver_screen.py` — bounded 2,112-configuration search.
- `g053_results.json` — 16 fully recorded native/counterfactual worlds,
  384 scheduling/relabel trials, and 80 context comparisons.
- `g053_receiver_screen.json` — bounded screen summary and examples.
- `g053_truth_table.csv` — eight native/counterfactual truth rows.
- `g053_context_table.csv` — 80 sender-context comparisons.
- `g053_verify_package.py` — event-by-event independent replay, integrity and
  reproducibility checks.
- `test_g053.py` — 47 targeted regression tests.
- `genesis_0_53_report.md` — analysis, controls, explicit limits.
- `G053_FILE_MANIFEST.json` — hash list of all included files except itself.

No changed file from the original Genesis or any inherited objective is
required. All source-integrity checks are part of release verification.
