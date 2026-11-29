# G-214 — native convergence probe

G-214 integrates the helper into G-213's regenerative tree without adding module agents or packet agents. Helper retirement now participates in the native release computation. **Complete restoration still is not a necessary predecessor of every next-input interaction.**

The remaining dependency is explicit: core release requires X/W leaf completion; gate-copy release requires Y/Z; exact renewal requires all four. Both premature entries occur after 14 native interactions. A complete sixteen-state table covers every subset of leaf completions after the other restoration work converges.

- Integrated candidate: 1,386 states, 5,267 edges; every maximal two-packet execution finishes with exact final renewal after 32 interactions, but protected intermediate renewal is not mandatory.
- Two direct core/helper coupling controls: 232 states and 740 edges each; both stop after 12 interactions with permanent Delta cycles and no successful renewal.
- Kernel unchanged; identical successive packets; no live rewiring, prepared replacement gates, bank, or scheduler restriction. The exact acceptance contract is retained.
- Six focused tests plus 11 existing kernel/archive tests pass.

[Full report](genesis_2_14_report.md) explains the construction, local invariants, failure, and distinction between finite verification and general proof.

```powershell
python -S g214_probe.py
python -S -m unittest -v test_g214 test_genesis
```

Files: `g214_integrated.py` prepares the candidate; `g214_probe.py` runs the inherited exhaustive explorer and extracts causal evidence; `g214_graphs.json` preserves all reachable choices; `g214_evidence.json` preserves witnesses and counts; `test_g214.py`, `g214_tests.txt`, and `g214_validation.json` record verification. `g214_obstruction_notes.md` retains the independent local analysis.

The probe writes only its two G-214 evidence artifacts. The three-packet success extension is not triggered because two-packet safety fails.
