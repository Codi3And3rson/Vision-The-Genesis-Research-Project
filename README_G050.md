# Genesis Seed 0.50 — G-050: Two-Input Endogenous NAND

**Objective:** Demonstrate a native two-input logic gate in the unchanged six-rule Genesis interaction-combinator kernel. Four complete initial worlds have the exact same wiring and differ **only** in the gamma/delta symbols of original agents **2 and 6**. After initialization the experiment invokes `Universe.rewrite` exclusively; no host packets, connects, gate selections, or changes to the foundation.

## Demonstrated result

Gamma (`G`) represents 1; delta (`D`) represents 0. Both the native-born carrier delivered to the fixed original delta receiver 3 **and** the surviving delta register 4 terminal token compute NAND:

| Initial bit A (agent 2) | Initial bit B (agent 6) | Carrier and register output |
|---|---|---|
| G | G | D |
| G | D | G |
| D | G | G |
| D | D | G |

Eight original agents and nine original wires; **one** active principal–principal pair at time zero. The receiver reacts exactly once, always with a **native-born** principal carrier, and the terminal register always links to a **native-born** principal peer. Rewrites to quiescence: GG **7**, GD **4**, DG **17**, DD **9**.

Robustness: 384 scheduling/relabeling comparisons and 160 additional random scheduling trials, with identical value, receiver ancestry, and rewrite counts. The base four histories collectively contain 37 independently replayable native rewrites. **The complete inherited and new regression suite passed 1,366/1,366 tests in five disjoint groups**, including **52 new G-050 tests**. Group logs and machine-readable results are included.

## Running the experiments

From the extracted ZIP root with Python 3.11 or newer:

```bash
python g050_nand.py
python -m unittest -q test_g050
python g050_verify_package.py --full
```

All packages prior to G-050 are inherited unchanged from G-049. G-050 adds `g050_nand.py` (initialization, runner, controls, experiment), `g050_verify_package.py` (independent event replay and checksum verifier), `test_g050.py` (targeted regressions), `g050_results.json` (complete events, final and initial states, counterfactual controls), two readable CSVs, this README, and the full scientific report.

The event recorder distinguishes original agents from all agents born via native commutation. `G050_FILE_MANIFEST.json` checksums every included file except itself and pins the inherited G-049 archive.

## Interpretation and limitations

G-050 **proves a finite two-input NAND computation for the four tested input worlds**. It does not prove that a Genesis inhabitant can assemble a circuit, supply fresh inputs after initialization, autonomously make choices, refresh its resource budget, or create independent entropy. The bits are independently set by the experimenter **before** native execution. NAND's mathematical functional completeness does not itself establish the existence of a native circuit-composition or programmable logic compiler.

The target asked for a nontrivial two-input function, ideally XOR. **NAND**, not XOR, was demonstrated; NAND is sufficient as a logical building block for a possible later construction of XOR using multiple gates, if native inter-gate wiring and carry propagation can be verified.

See `genesis_0_50_report.md` for topology, truth table, causal ancestry, source-cut controls, audit boundaries, and the proposed G-051 experiment.
