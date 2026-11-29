# Genesis Seed 0.19 — G-019 reproduction guide

**Core scientific result:** seven-message persistent communication **not found** in 12,288 tested configurations. Two four-response traces were independently replayed. A native-only receiver-port absorption invariant was demonstrated and tested across 13,918 local rewrites.

## Requirements

Python 3.11+ standard library; no external dependencies. Extract the ZIP, open a terminal in `genesis_seed_0_19`, then run:

```powershell
python -m unittest -q
python g019_archive.py verify
python g019_verify.py verify
```

For full numerical recomputation of the 12,288 worlds:

```powershell
python g019_verify.py verify --full
```

For independent recomputation of the two deterministic mutation searches (takes longer):

```powershell
python g019_verify.py verify --include-mutations
```

You can also reproduce each independent cohort, writing to a **new** filename:

```powershell
python g019_screen.py --start 60000 --n 2048 --size 13 --output my_g019_screen.json
```

The source-policy implementation is in `g019_lab.py`; randomized native-only property checks are in `g019_invariants.py`; `g019_event_archive.json` records both controlled traces and hashes; `g019_archive.py` independently replays every input attachment and original-law rewrite.

## Experimental definitions

- **An eligible world:** a quiescent generated interaction graph with a fixed two-port receiver and an accessible gamma source.
- **A pulse:** one externally attached delta with nearest-source selection; equivalent shortest-distance ties are resolved by a port-labeled structural fingerprint, or rejected if unresolved. No source choice is based on numeric node IDs.
- **A qualifying response:** original receiver survives; attachment does not directly edit its two-port readout; at least one native rewrite changes that readout; the final state differs from the pre-input state; quiescence returns.
- **A streak:** number of *consecutive* qualifying responses from pulse one. Receiver lock does not become a success just because native activity continues elsewhere.
- **The seven-response objective:** seven consecutive qualifying responses, with the first four checked against gamma, epsilon, and no-input controls for the selected witnesses.

Source files and the older Genesis experiments are preserved; all new investigations appear in `g019_*.py` and `test_g019.py`.

This is a mathematical computation experiment, not a demonstration of life, general intelligence, metabolism, autonomously sourced information, indefinite communication, or biological reproduction.
