# Genesis Seed 0.16 — Native Port-Token Relay and Reuse Search

G-016 separates a *graph-native token delivered across a multi-hop wire* from the weaker G-015 measurement of a changing two-hop graph neighborhood. The original interaction-combinator `genesis_kernel.py` and all other Seed 0.15 Python sources are unchanged.

## Run the release

Python 3.11+ (standard library only):

```powershell
python -m unittest -q
python g016_verify.py verify
python g016_archive.py verify
```

The full verifier recomputes three 512-configuration port-readout cohorts, checks 256 node-label invariance trials, verifies all eight native-law relay histories, checks inherited source hashes and file integrity. To check integrity and the recorded result without recomputing the 1,536 screens:

```powershell
python g016_verify.py verify --fast
```

New reusable research commands, without overwriting original reports:

```powershell
python g016_port.py screen --start 8192 --seeds 64 --output my_g016_screen.json
python g016_port.py verify --output my_g016_screen.json
```

## Experiment A: deliberately constructed, **one-use** communication relay

- A 4-gamma chain is prewired on auxiliary-to-principal ports and ends at a pre-existing delta anchor (its auxiliary port 1). No active native pairs exist until an input is externally attached at the source principal port.
- An incoming epsilon triggers 4 consecutive gamma-epsilon native rewrites. The final rewrite connects a newly created epsilon to the stable delta output port.
- An incoming delta triggers 4 gamma-delta commutations and leaves a delta token on the same stable output port.
- Incoming gamma triggers a single gamma-gamma interaction but **does not change the output port relative to the no-input control**. Therefore the channel provides two positive distinguishable arrivals (delta, epsilon), not a fully self-delimiting three-valued protocol.
- Removing **any one** of the four original links prevents delivery of the epsilon token; the same controls hold for delta.
- Both delivered tokens are descendants of the externally attached input, as checked by rewrite-step lineage. No encounter or new contact law is used after the input is attached: all transduction uses original native laws.
- The source is consumed. Attaching a second input through the same source interface is impossible. This is *not* reusable communication or an autonomous message sender.

`g016_port.py` defines the circuit and the passive port-state observable. `g016_archive.py`, `g016_relay.sqlite`, and `g016_relay_witness.json` independently replay eight native-law histories, including all four link ablations. The input attachment and cut edges are explicit **experimental initial conditions**, not secret rewrite steps.

## Experiment B: stronger, repeated port-output assay

The G-015 reference graph is tested again, now measuring only changes of the **exact existing output port's neighbor type/port index** during native rewrites. Neither sensor-shell hashes nor observer knowledge of the rewrite rule count as a message. Both gamma/delta input branches must cause different port-event sequences, each must have input-ancestry participation, and both must differ from full raw no-input and no-contact controls. We also exclude direct experimental contact touching the output anchor and require its survival. The world continues across four externally supplied inputs without resetting, while counterfactual arms exist only for causal comparison.

The three 512-case cohorts are `g016_calibration.json` (seeds 0..127), `g016_holdout_a.json` (2048..2175), `g016_holdout_b.json` (4096..4223); each crosses 4 critical-damage variants. The latter two physical-seed ranges were new to this G-015/016 protocol, but **all cases share the same handpicked seed-141 reference graph**. Results: **22/1,536** states demonstrate one qualifying port-level response; **0** demonstrate two consecutive qualifying responses and **0** demonstrate three.

## Limitations

This is an engineered graph in a mathematical formalism with known universality, not a discovered living entity, proof of an independent civilization, new theorem about interaction combinators, autonomous sender, arbitrary program interface, three-way reliable communications protocol, or self-maintenance. Native symbols arriving at a port are still measured by a passive laboratory detector; the circuit itself has no semantic decoder, stateful protocol, or source regeneration. G-015 contact-model reuse results are finite and sampled; failure to find reusable port communication in this family is not a universal impossibility proof.

See `genesis_0_16_report.md` for experimental evidence and exact interpretation.
