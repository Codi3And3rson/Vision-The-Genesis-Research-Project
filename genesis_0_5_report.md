# GENESIS G-005 — Critical-Function Loss and Resource-Assisted Recovery

**Date:** 2026-11-22  
**Status:** Completed, independently replay-verified **negative result** under the tested conditions.  
**Research question:** Can ordinary interaction-combinator rewrites restore the G-004 input/output behavior after loss of a component previously shown to be essential, with finite mathematical resources present but no programmed repair operator?

## 1. Prior witness and preregistered task

G-004's selected 8-agent graph was externally generated with seed `121`. Its input is `(4,0)` and output is `(5,1)`. In its specific 24-rewrite assay, gamma and delta stimuli leave the output node present, while epsilon causes it to disappear. The result is an **operational readout**, not independently established biological function or a reusable logic gate.

Removing gamma node `3` (an internal component, not either interface node) causes epsilon to leave the output present, eliminating the input/output distinction. This demonstrates a real loss of the *measured* function, whereas G-004's five other non-interface deletions had no effect on that readout.

The node-3 removal also disconnects input node `4` from output node `5` in the original graph:

- Before deletion, nodes `2,3,4,5,6,8` form one connected component.
- After deletion, node `4` is isolated, while nodes `2,5,6,8` remain together; nodes `1,7` are separate.

## 2. Why this matters mathematically

**Non-merger invariant:** Under the six existing interaction-combinator rewrite rules, independent connected components cannot spontaneously acquire an edge between them. Every rewrite operates on a principal-port-connected pair within one component; any replacement agents and their connections inherit that component's connectivity. A rewrite can split a component or remove its nodes, but cannot connect formerly distinct components.

This has two implications:

1. If a disturbance separates the input from the output, and no redundant connection exists, the missing causal connection cannot regenerate through native graph rewrites.
2. The current substrate also has no native contact or collision mechanism through which separate resource structures can meet. External initial-condition wiring can provide contact, but that is an experimental action, not spontaneous construction.

The audit exercised 96 initial graph/scheduler cases, checking 3,312 lawful rewrites without observing a violation. The invariant also has a direct argument from the locality of the rewrite rule and does **not** depend on treating finite computational testing as proof.

This does **not** imply that every kind of self-repair is impossible in interaction combinators. Preconnected structures can perform sophisticated computations and could incorporate redundant or generative circuitry. It identifies a concrete restriction for reconnection after causal separation.

## 3. Experiment

Both arms use the same unchanged Genesis kernel and the same G-004 functional readout.

- **One-sided reservoirs:** 48 seeded finite graphs (4–6 agents) connected through an open port on the input side before node 3 is deleted.
- **Two-sided reservoirs:** 48 seeded finite graphs connected to both sides of the future cut before deletion; every two-sided candidate has a real pre-existing path between input and output after node 3 is removed.
- For each reservoir, create an intact control and a separately damaged copy. Both receive only the original six local rewrites after initialization.
- At rewrite counts `0,1,2,4,8,12,16`, independently probe each copied branch with gamma/delta/epsilon stimuli, up to 24 native rewrites per probe, and compare the operational readout.
- A candidate would have to **lose the task immediately after damage**, then reacquire it at two later checkpoints while its intact control retains the task. This would count only as *delayed functional compensation*, not as proven self-repair.
- Separately archive three damaged worlds and their native-rewrite event histories in SQLite. The deliberate component removal is preserved as an initial-condition difference, not misrepresented as a lawful event.

## 4. Results

| Condition | Trials | Original task functional in intact control at checkpoint 0 | Task lost immediately after node deletion | Later delayed-compensation candidates |
|---|---:|---:|---:|---:|
| Resource connected on one side | 48 | 48 | 48 | **0** |
| Resource preconnected across both sides | 48 | 48 | 48 | **0** |
| **Total** | **96** | **96** | **96** | **0** |

There were 672 paired observation checkpoints (96 worlds × 7 checkpoints), corresponding to 4,032 probe runs when the intact and damaged worlds and three probe types are counted separately. The intact controls retained the declared G-004 task at all observed checkpoints. **None of the damaged branches restored that task by checkpoint 16.**

Connectivity at the first damaged checkpoint:

- One-sided: `0/48` connected input to output; all remain disconnected throughout observation.
- Two-sided: `48/48` had a pre-existing input-to-output connection after node removal. These paths are externally prewired; they did not restore the measured task during the tested interval.

Archive replay and full independent computational recomputation of the manifest both passed. **47/47 automated tests pass**, including the original 39.

## 5. Interpretation

**No functional recovery was found in this finite experiment.** The failure is not evidence that all possible interaction-combinator configurations are incapable of repair or reproduction. It is evidence against this specific recovery mechanism and task under the declared small-reservoir search and observation budget.

A stronger finding is the architectural restriction: pure port-graph rewriting is **not by itself an encounter physics**. It does not provide a natural means by which independently disconnected inhabitants or materials can collide and connect. This limits our ability to investigate unanticipated resource acquisition and rebuilding following complete separation.

We must not hide that limitation by inserting a hardcoded `repair()` function, a preprogrammed organism, or an artificial success condition.

## 6. Next falsifiable study: G-006 — Native Contact and Resource Exchange

Compare two minimal, explicitly distinguished substrate hypotheses:

**H0: Closed interaction-net universe.** Keep the three symbols and six native rules, with all material interactions occurring in a single initially preconnected graph. Investigate what actual autonomous organization is reachable without any new contact law.

**H1: Local encounter rule.** Add *one generic environmental contact rule*, applying to any compatible free ports in the same local position, without referencing organisms, repairs, reproduction, or desired functions. Document it honestly as a **new physics hypothesis**, not as a consequence of the six existing interaction rules.

Under identical resource budgets, measure whether component loss can be followed by reattachment and restoration of a measured, independently reusable function, including negative controls and additional perturbations. Compare the descriptive complexity of H0 and H1 and seek the smallest change justified by evidence.

The next result should identify whether the missing ingredient is **contact**, **functional redundancy**, **an open resource flow**, or something more fundamental.

## 7. Verification

```powershell
cd C:\Users\Andersons\Desktop\genesis_seed_0_5
python -m unittest -v
python genesis_recovery.py verify --source functional_report.json --report recovery_report.json --db recovery_world.sqlite
```

No human-side validation is required to treat the present isolated-lab run as completed. The above commands are optional independent replication.

### Reproduce as a fresh experiment

```powershell
python genesis_recovery.py experiment --source functional_report.json --trials 48 --steps 24 --report independent_recovery.json --db independent_recovery.sqlite
```

The harness refuses to overwrite existing artifacts. It includes a report content hash and re-evaluates all candidate histories when verifying.
