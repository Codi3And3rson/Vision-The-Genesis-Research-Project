# Genesis Seed 0.40 — G-040: native second-triggered gate release

**Result: G-040 finite-circuit acceptance under the declared host-contact model.** A single physical second-message gate (one predeclared agent/principal port, unchanged for both first-input histories) becomes free only after the first message. An additional, initially protected third gate remains protected after both first-input histories and after the external second contact, then is **released by the native second-message rewrites in all four two-message histories**. A fixed three-agent gamma/delta packet accepts both second-symbol values with identical geometry. No internal host rewiring or bit-dependent gate selection occurs.

The construction repeats through nine **prebuilt** message stages, producing 512 distinct nine-bit terminal observations from 512 tested words, with native changes on each new output lane and preservation of all earlier lanes. This is a finite, host-driven, spatially preconstructed cascade, **not** spontaneously regenerating computation, native packet manufacture, or independent life.

## Reproduction (Python standard library)

```bash
python -m unittest -q test_g040
python g040_verify_package.py
python g040_verify_package.py --full
python g040_cascade.py
python g039_verify_package.py
python -m unittest -q test_g039
```

`--full` recomputes the defined **24,864** bounded search designs (22,432 dormant eligible), verifies 58 schedule/relabel conditions, and exhaustively recomputes all **8 + 16 + 32 + 64 + 128 + 256 + 512** input histories for circuit lengths three through nine. Default verifier checks source integrity and independently replays all archived native steps for the three- and four-message experiments. G-039 and the original six-rule kernel are inherited without alteration.

## Release contents

- `g040_cascade.py` — finite prebuilt gate-clock-receiver construction, immutable port roles, explicit external packet contacts, native event traces, bounded family search, counterfactual controls, relabel/scheduler experiments.
- `test_g040.py` — 40 regression tests covering actual second-only release, full information preservation, native causality, all-packet consistency, and inherited hashes.
- `g040_results.json` — complete native event histories for all 8 three-input and 16 four-input words; summaries for full 5–9-bit enumerations, the exhaustive bounded design family and robustness controls.
- `g040_verify_package.py` — independent release/inheritance verification, native event replay, optional complete recomputation.
- `g040_truth_table.csv` — four-message truth table with end-state token descriptions and native step counts.
- `genesis_0_40_report.md` — design, findings, methods, limitations, G-041 objective.
- `G040_FILE_MANIFEST.json` — SHA-256 of all release files except itself.

## Important scientific boundary

The original G-037 two-successor *idealized shared second dock* is **not used by this protocol**. Its remaining relay circuit stays physically in the initial world but is not contacted for subsequent messages. G-040 uses a single dedicated stage-2 port with the same physical agent ID after either first input. Each subsequent stage has its own separately predeclared gate, and hosts still build/attach each packet. Each message is stored on a distinct output lane; several lane endpoints are principal-locked, with no native rewrites repairing those locks. Adding capacity requires constructing additional lanes **before** input begins. No endogenous generation or autonomous renewing interface has been shown.

## Full regression run

Completed in the current G-040 working environment: early inherited tests **330/330**, middle inherited tests **143/143**, and recent tests including the 40 new G-040 cases **387/387**, totaling **860/860 passed**. The early group emitted inherited non-fatal `ResourceWarning`s for unclosed SQLite connections. All checks use the original unchanged kernel.
