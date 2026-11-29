# Genesis Seed 0.49 — G-049: Closed-Net Native Binary Inversion

**Result:** A six-agent initial universe with **exactly one active pair** performs a causal **binary NOT** transformation using only the six founding interaction-combinator rules. The first input is the symbol of one predeclared original agent (`gamma` or `delta`); the same initial wire geometry is used for both. Later rewrites create a **new opposite-symbol carrier**, activate the **same original receiving agent**, and leave distinguishable terminal observations at a surviving register. **No host packet or wire action occurs after initialization.**

**Scientific boundary:** This is a deterministic transformation of a host-chosen initial input, not spontaneous independent information generation. It does not demonstrate two independently chosen serial messages, a sustainable native service, self-renewing hardware, intelligence, or life.

## Reproduce (Python standard library)

```bash
python -m unittest -q test_g049
python g049_verify_package.py
python g049_verify_package.py --full
python g049_endogenous.py
```

G-049 inherits the entire unmodified G-048 research archive. The full verifier checks SHA-256 hashes, confirms all 495 inherited files and the pinned 120 founding Python modules, independently replays every archived event, proves that only the input agent's symbol differs between the two seeds, and recomputes the results from source. `g049_regression_groups.json` contains all five disjoint test commands and results. **All 1,314 tests passed**, including **62** new G-049 tests. The verifier independently replayed **10** native rewrites.

## The six-agent initial net

Agent 1 is gamma (source trigger), agent 2 is **gamma or delta** (initial bit), agent 3 is gamma (single receiving inlet), agent 4 is delta (persistent register), agent 5 is delta (helper), agent 6 is gamma (helper). All edges below are identical in both initial conditions:

| Edge | Port A | Port B | Purpose |
|---|---|---|---|
| 0 | `(1,0)` | `(2,0)` | Sole initial active pair |
| 1 | `(3,1)` | `(4,1)` | Stable initial readout |
| 2 | `(1,2)` | `(6,0)` | Gamma-helper connection |
| 3 | `(2,1)` | `(5,0)` | Delta-helper connection |
| 4 | `(3,0)` | `(2,2)` | **Fixed** receiver inlet |
| 5 | `(6,2)` | `(1,1)` | Native crossover route |

The source pair is the sole initial active pair; the receiver principal is connected to an auxiliary, not to an initially active source principal. The receiver and register are in the same connected component as the source.

## Exact two-input counterfactual

| Host-selected **first** symbol at initialization | Native-born **second** carrier | Native rewrites to quiescence | Register's final `(4,1)` token |
|---|---|---:|---|
| Gamma (`G`) | Delta (`D`) | 3 | `linked(delta, principal 0)` |
| Delta (`D`) | Gamma (`G`) | 7 | `linked(gamma, principal 0)` |

Both register tokens initially equal `linked(gamma, auxiliary 1)`. Their difference is produced by native rewrite events, not by an initial second-bit wire change. The `G` input follows `gamma–gamma → gamma–delta → gamma–delta`: the helper commutation creates the delta carrier later delivered. The `D` input first performs gamma–delta commutation and makes a new gamma carrier available immediately; that carrier activates the fixed receiver next. Further native rewrites settle the D register's final principal-port observation.

The recorded event-parent graph supports the causal chain. Its activation records start with the sole original pair; every later active pair was created by a preceding rewrite. The receiving carrier is checked to be a native-born agent, and the register is checked to survive both worlds.

## Controls and bounded search

- Removing the initial active-pair edge: **zero rewrites**, no delivery, unchanged register (`G` and `D`).
- Severing the fixed receiver link: source computation can occur but **no receiver delivery or record** (`G` and `D`).
- Severing the auxiliary crossover bridge: removes the later `G → D` delivery while retaining the directly born `D → G` path. This is a distinct causal intervention, not a general impossibility result.
- Limiting computation fuel interrupts delivery; insufficient capacity blocks a gamma–delta commutation.
- All **four** gamma/delta assignments of the two helper symbols were tested with unchanged geometry; only `(helper 5=delta, helper 6=gamma)` completed the strict opposite-symbol delivery and distinct terminal recording in both cases.
- Scheduling permutations and agent relabelings reproduce the same output and native rewrite count. Timing of particular D-side events can vary with legal scheduling, without changing terminal evidence.

The six-agent net was discovered through a *bounded and heuristic* circuit search and a local edge-deletion study; it is **not** a proven global minimum, nor an exhaustive search of all Genesis nets.

## Information-theoretic boundary

For a fully specified finite initial world and a deterministic scheduling policy, all subsequent worlds are deterministic functions of that initial world. No new independently random bit can be inferred from the observation that an output varies between *different initial worlds*. In this witness the second bit is `NOT(first bit)` and hence `H(second | first) = 0`. This is a useful native signal **transduction**, not a new independent choice. The kernel's resource capacity and fuel are host-provided finite budgets.

## New files

- `g049_endogenous.py` — six-agent circuit, native execution and activation-parent tracing; helper panel, controls and invariance trials.
- `g049_results.json` — archived full source/receiver traces for both inputs, control results, and bounded helper panel.
- `g049_truth_table.csv` — both counterfactual inputs and native resource usage.
- `g049_causal_trace.csv` — all 10 archived native rewrites, including their activation lineage and SHA-256 states.
- `g049_verify_package.py` — independent replay, package integrity, inherited source checks and full recomputation.
- `test_g049.py` — targeted source-level and tamper-detection regression tests.
- `genesis_0_49_report.md` — mathematical construction, causal proof, resource limits, and next hypothesis.
- `g049_explore.py`, `g049_reduce.py`, `g049_pilot.py`, `g049_extend_search.py` — exploratory scripts retained to document the candidate-discovery process; **not** evidence of global optimality.
- `G049_FILE_MANIFEST.json` — checksums of all release files, excluding itself.

## Next objective — G-050

Build a fully connected closed-net **two-input logic operation** where a later native-born binary carrier depends on *two independently varied initial source symbols* (for example XOR), rather than simply copying or inverting one bit. Require the same initialized topology for all four input combinations, causally necessary native operations, a common surviving register, rigorous no-source and cut controls, and no host contact or rewiring after initialization. This tests compositional information processing rather than a second independent random bit.
