# Genesis Seed 0.52 — Module-boundary audit and symbol-only carrier screen

## Objective

Determine whether the G-050/G-051 native NAND lineage has an **isolated, reproducible, symbol-only output interface**: the only information needed by a downstream gate should be the gamma/delta type of a native-born incoming carrier, independent of the carrier's remaining auxiliary connections to its sender.

**Result: strict modular isolation not demonstrated.** A single-wire topological partition exists and is certified, but cutting the arriving carrier's two auxiliary wires changes the G-051 final readout for two of the eight input combinations. The two restricted source/receiver screens found no working *free-auxiliary* modular NAND pair in their tested families.

## Evidence

- `g052_isolation.py`: eight full native baseline worlds, eight explicitly host-intervened cut controls, root-to-receiver provenance, native event traces, and scheduler checks.
- `g052_sender_screen.py`: 128 cuts of seven optional G-050 sender edges, four inputs per candidate. Two preserve correct native-born first-carrier types for all four binary inputs; both still have two occupied carrier auxiliary ports.
- `g052_decoder_search.py`: 8,064 G-051-derived, seven-agent isolated-receiver trials, four input combinations each, in which the incoming carrier's auxiliary ports start completely free. No candidate computes NAND. **Restricted family only**.
- `g052_results.json`, `g052_sender_screen.json`, `g052_decoder_screen.json`: full archived input data, outcomes and event evidence.
- `g052_truth_table.csv`: eight initial symbol words, baseline and intervention readouts.
- `g052_verify_package.py`: checksums, complete original-kernel event-by-event replay, counterfactual host-disconnect accounting and optional full study recomputation.
- `test_g052.py`: targeted reproducibility tests.

## Reproduce

From the extracted archive directory:

```bash
python -m unittest -q test_g052
python g052_verify_package.py --full
python g052_isolation.py --write
python g052_sender_screen.py
python g052_decoder_search.py
```

The first two commands verify the release without modifying any founding source. The latter three deliberately regenerate the archived experiment outputs. All 1,447 inherited-plus-G-052 regression tests passed across six disjoint groups. The full suite can be rerun through `python g052_regressions.py`.

## Native versus external

Baseline experimental worlds are constructed only at initialization and subsequently call the original `Universe.rewrite`, with **zero** runtime host actions. For the deliberate auxiliary-severance counterfactual, exactly two reciprocal wire pairs are disconnected by host code **during execution** just before the incoming carrier is consumed. The counterfactual is NOT an autonomous Genesis computation.

## Limits

The negative bounded-search results do not prove that canonical message normalization is impossible under the six native rules. They do not establish XOR, general-purpose modular gates, unbounded memory, open-ended invention, or self-sustaining computation. The founding kernel and all prior released files are unchanged.
