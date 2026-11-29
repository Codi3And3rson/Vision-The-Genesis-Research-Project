# Genesis Seed 0.45 — G-045: Native Pointer Handoff with Finite Binary Register Inheritance

**Outcome: positive finite native pointer handoff and eight-bit write-once binary recording; negative for autonomous fixed-dock service.** The original six `Universe.rewrite` rules and all inherited G-044 files remain unchanged.

## What is new

A permanent delta root `R` keeps the same auxiliary port `(R,1)`. A three-agent input packet has a **constant gamma carrier** and a gamma helper, plus a variable gamma/delta payload. The host attaches the carrier principal to the **current** pointed-to gamma gate principal. Three strictly native rewrites then:

1. Transfer `(R,1)` to the packet helper's auxiliary port.
2. Transfer `(R,1)` again to the next preconstructed gamma gate's auxiliary port, freeing its principal to receive the next message.
3. Write the payload to an independent predeclared delta register by gamma–gamma (G) or gamma–delta (D) interaction.

The register reads **free** for G, or **connected to a delta principal** for D. Later messages leave earlier registers alone. The packet topology is the same for both symbols; only the payload's symbol differs. No native rewrite exists before external contact. Each stage uses a new physical gate and a previously allocated receiver register.

## Results

- **256/256** binary histories of length 8 complete successfully and produce **256 distinct eight-register readout vectors**.
- **64/64** alternating G/D messages complete: **192** native rewrites, **128** native-born agents (four per D), **258** preconstructed seed agents, **192** host-manufactured packet agents, and **194** agents remaining.
- The survivor root points to a ready next gate after each message; previous register values are preserved.
- **32** relabeling trials and **12** scheduling trials pass for the fixed eight-stage witness family.
- Controls: a prepared-but-unattached packet triggers **0** rewrites; a disconnected packet contact triggers native activity but changes **neither** the root nor any register.
- An auxiliary unary relay demonstrates **64 consecutive native pointer moves** for each of the two same-symbol mirrored architectures. A complete **104-design** two-agent packet survey finds no direct two-symbol pointer renewal, and all **104** opposite-symbol contacts lock the anchored principal.
- **48** local rule/port configurations independently check the fixed-root pointer transfer/lock classification.

## Scientific boundary

**The strict G-045 autonomous service acceptance criterion is not met.** The host must manufacture the packet, **read the moving pointer from the root**, and **attach the packet to a different physical gate on every message**. The host does not edit the root's pointer edge, but it still routes every incoming input. No reusable fixed physical dock, automatic external message sensing, native production of fresh communication gates, or unbounded binary recording is demonstrated. The seed initially contains a complete gate/auxiliary circuit and one independent receiver per future message. The memory is **write-once, preallocated, and linear in the message budget**.

The partial positive result is precise: **native computation—not host rewiring—changes the root pointer to the next prebuilt gate and writes input-dependent native register observations**. The readout vector is observed by the experimenter rather than internally interpreted by Genesis.

## Reproduce (Python standard library)

```bash
python -m unittest -q test_g045
python g045_verify_package.py
python g045_verify_package.py --full
python g044_verify_package.py
python g045_binary_pointer.py
python g045_pointer.py
```

Run inherited test groups:

```bash
python -m unittest -q test_genesis test_explorer test_invariant test_resilience test_recovery test_functional test_contact test_exchange test_bridge test_assimilation test_g011 test_g012 test_g013 test_g014 test_g015 test_g016 test_g017 test_g018 test_g019 test_g020
python -m unittest -q test_g021 test_g022 test_g023 test_g024 test_g025 test_g026
python -m unittest -q test_g027 test_g028 test_g029 test_g030 test_g031 test_g032 test_g033 test_g034 test_g035 test_g036 test_g037 test_g038 test_g039 test_g040 test_g041 test_g042 test_g043 test_g044 test_g045
```

## New files

- `g045_binary_pointer.py` — finite binary pointer-plus-register construction and 256-word complete survey.
- `g045_pointer.py` — native unary pointer-transfer witness, rule-local classification, 104-design direct-contact screen.
- `test_g045.py` — targeted regressions and event-hash tamper detection.
- `g045_verify_package.py` — independently reconstructs host operations and replays every archived native rewrite; SHA-256 inheritance checks; optional full recomputation.
- `g045_binary_results.json`, `g045_pointer_results.json` — native event histories, evidence and controls.
- `g045_binary_truth_table.csv`, `g045_pointer_handoff_trace.csv` — readable output tables.
- `genesis_0_45_report.md` — experiment protocol, proof sketch, results and limits.
- `G045_FILE_MANIFEST.json` — SHA-256 of all packaged files except the manifest itself.

## Next falsifiable question — G-046

Can a **fixed external dock** trigger the natively moving gate or relay without an external host dereference of `(R,1)`? The next acceptance test must freeze the physical host contact location, use the same external packet protocol for both input symbols, make the native router responsible for contacting the selected gate, preserve an input-dependent internal readout, and distinguish genuine native routing from any preactivated or disconnected control. Unbounded capacity is a separate later question.
