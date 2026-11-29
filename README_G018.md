# Genesis Seed 0.18 — Four-step, fixed-receiver, two-port response

**G-018 result:** Under the unmodified Genesis interaction-combinator kernel,
three relabel-robust witnesses and one label-sensitive witness show **four**
sequential, delta-triggered native changes at one *surviving* agent's **two fixed
auxiliary ports**. The world is never reset between the four inputs. The fifth
and sixth input still trigger a native rewrite but do not change the readout.
This is a **finite two-port readout**, NOT a self-renewing channel or an autonomous
communication protocol.

## Reproduce (Python 3.11+, standard library only)

From the extracted `genesis_seed_0_18` directory:

```powershell
python -m unittest -q
python g018_replay.py verify
python g018_verify.py verify --fast
python g018_verify.py verify
```

The complete verifier recomputes six 2,048-world screens (12,288 trials total)
and checks the raw result JSON, independent event replay, all inherited Python
sources, four witness counterfactuals, scheduling, and numerical-ID relabeling.
The fast verifier skips the six screen recomputations but verifies the witnesses
and source/archive integrity.

To run a NEW screen without overwriting the historical results:

```powershell
python g018_search.py --start 30000 --n 1024 --size 13 --sequence dddd --source-policy nearest --readout dual --output g018_new_screen.json
```

The exact command line has `--start`, `--n`, `--size`, `--sequence`,
`--source-policy`, `--receiver-policy`, `--open-probability`, `--readout` and
`--output`; the `source-policy` defaults to `farthest`, but the successful
protocol uses `nearest`.

## Protocol and controls

1. Generate each seeded random interaction net using the unchanged
   `genesis_explorer.random_net`, then evolve it under the original six rules
   to quiescence, with the original minimum-ID scheduler.
2. Predeclare the first eligible auxiliary-to-auxiliary receiver link.
   The **fixed readout** consists of the existing receiver's **both** auxiliary
   ports (their peers' symbols and port indices), without ever editing either.
3. Before each pulse, choose the **nearest graph-connected gamma agent with a
   free principal port**. Numeric agent ID breaks distance ties. Attach one
   new delta on that free port as an EXTERNAL input event. The choice of source
   does not inspect the desired output.
4. Apply the six original rewrite rules to quiescence. Check whether a **native
   rewrite** changed either receiver auxiliary port, not the external
   attachment, and whether the same receiver survived.
5. Repeat four times in the SAME unreset world. For each pre-pulse state,
   compare counterfactual gamma and epsilon inputs and the inert no-input arm.
6. Use two additional delta pulses to test whether the channel remains usable.
   Sample other rewrite schedules and renumber the original node IDs.

All inputs are supplied by the experimenter. No automatic source injection,
repair, receiver clearing, material recycling, or additional physics is present.
The host's finite capacity and computation-fuel budgets are explicit.

## Principal result

Four witnesses: `8764` (13 agent initial generator), `10097` (13), `25985`
(9), `26171` (9). Each has exactly four successive output changes with native
rewrite counts **2, 1, 2, 1**. Every one of the first four delta outcomes
is distinguishable from gamma and epsilon counterfactual outcomes at the same
pre-pulse world state. After four pulses, **both** receiver ports are connected
to delta principal ports. The G-017 port-lock lemma then prohibits further
changes at this particular receiver while it remains intact.

**Numerical-ID sensitivity:** The first three witnesses pass all 64 sampled ID
relabelings each. Witness 26171 passes only 32/64 because the nearest-source
choice uses numeric IDs to break distance ties. This fourth witness is retained
as a documented policy-sensitivity counterexample, not counted as robust.

The six cohort summaries are in `genesis_0_18_report.md` and their full 12,288
rows are in `g018_*.json`. `g018_witnesses.json` contains all branch
counterfactuals, timing, scheduling and relabel trials. `g018_event_archive.json`
contains 56 SHA-256-linked actions across four worlds (24 external input events,
32 verified native rewrites), including full initial and final states.

**Limitations:** No fixed *single port* yielded four events in the same
13-agent comparison. The multi-port readout provides two observable positions;
it is not a message emitted to another structure. We tested repeated delta
inputs; different gamma/epsilon inputs were counterfactual controls, not a
validated arbitrary-symbol sequential protocol. This is finite receiver
saturation, not self-sustaining communication, self-maintenance, intelligence,
or autonomous life.
