# Genesis Seed 0.15 — Live Output-Event Laboratory

G-015 is a falsifiable experiment in **two successive causal input-dependent events in a single persistent world**, not an autonomous organism and not the snapshot-only assay used by G-014.

## Reproduce the release

Python 3.11+; core experiment requires only the Python standard library.

```powershell
python -m unittest -q
python g015_verify.py verify
python g015_archive.py verify --db g015_world.sqlite --witness g015_witness.json
```

The second command independently regenerates **all three 512-trial cohorts** and checks source hashes, two 64-label invariance screens, and the hash-linked SQLite witness archive. For quicker repeated integrity/replay checks without regenerating the 1,536 trial screen:

```powershell
python g015_verify.py verify --fast
```

To conduct a new independent cohort without overwriting the recorded data:

```powershell
python g015_live.py screen --start 2048 --seeds 128 --output my_new_g015.json
python g015_live.py verify --output my_new_g015.json
```

## Files

- `g015_live.py`: one continuous graph across actual contact-driven gamma/delta pulses; passive live rewrite-event observer, alternating live-input sequence, alternate-input/no-material/no-contact counterfactual controls, per-round checks.
- `g015_exploration.json`, `g015_holdout.json`, `g015_confirmatory.json`: complete 1,536 configurations with the raw per-round observational signatures, outcomes, and physical state hashes.
- `g015_archive.py`, `g015_world.sqlite`, `g015_witness.json`: all actual physical transitions and independent passive-observation replay for a two-round witness; no output event is injected by the archive.
- `g015_verify.py`, `SOURCE_INTEGRITY_0_15.txt`, `g015_manifest.json`, `SHA256SUMS.txt`: reproducibility and source-integrity checks.
- `test_g015.py`: 20 new regression and tamper-detection tests. All inherited tests remain intact.

## Limits and interpretation

Input agents are introduced by an external experimental procedure. Contacts occur under the **separately proposed spatial-contact law**, not the original six interaction combinator rewrites alone. An **output event is a read-only external detection of a resource-influenced native rewrite changing the two-hop neighborhood of a fixed output anchor**. There is **no graph-native output emitter**, dedicated communication protocol, autonomous sensor, resource acquisition, self-maintenance, or reproduction.

The no-material control may emit *endogenous* output-neighborhood events; these are counted. The stringent pass condition requires both gamma and delta to emit at least one resource-derived rewrite event, produce different raw observer signatures, differ from both raw no-material and no-contact controls, and preserve the output anchor under both input alternatives. Output detection is invariant under bookkeeping node-ID relabeling if physical port marks and output anchors are transported.

The live world is not rewound between its own four inputs. Counterfactual branches are constructed **only to establish causal effects at each pre-input state**; they do not represent extra operations by the same physical world. The run is finite and is not a proof of durable computational continuity.

See `genesis_0_15_report.md` for the counts, witness and limitations.
