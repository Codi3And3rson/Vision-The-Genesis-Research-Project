# Genesis Scientific Report — Objective G-053

**Date:** 23 November 2026  
**Research question:** Can an initially sender-dependent G-050 NAND carrier
be normalized through native computation into a standard observation usable
without knowledge of the sender's auxiliary wiring?

## Executive conclusion

**Bounded positive result in receiver-observation consistency; stronger
physical-normalization target remains open.** A newly identified nine-agent
circuit with an initially dormant gamma recipient and a fixed gamma marker
computes NAND from the two original independently selectable input agents.
In all four inputs the register's complete `g016_port.token` observation
agrees between (i) the unmodified native-only baseline and (ii) an explicitly
host-modified counterfactual in which both auxiliary links of the arriving
native-born carrier are severed just before its recipient interaction.

The equality is **exact at the selected port**, not equality of the whole
terminal graphs; their state hashes differ. The receiving port in three
branches still references an original gamma auxiliary port. Other initial
sender decorations can alter the baseline response, and the circuit produces
no standard, physically detached binary output pair. Full isolated NAND
composition, XOR, and arbitrary-sender interoperability remain unproven.

## Substrate and source integrity

All baseline worlds use the unchanged original `genesis_kernel.Universe` with
its six interaction rules for gamma, delta and epsilon. After initial
construction **the host calls only `Universe.rewrite`**. The host supplies no
agents, wires, packets, or output retargeting during baseline execution.
The operational scheduler chooses an enabled active pair; scheduling is
external machinery, not a newly invented native control law.

The archival control introduces exactly **two host `wires` disconnections**
per world at a specified event. It is used solely to test whether the
*receiver's final observation* depends on those upstream auxiliary wires.
These controls are not described as native rewrites.

The 576 inherited G-052 files (including its own manifest) and 120 original
founding Python modules are checked byte-for-byte during release verification.
The founding kernel SHA-256 is the inherited value
`67ae1afcbac32ca8d6422c95c331dfda5bba367cda8d6d4cfd2b85b9cec1ace2`.

## Construction

The nine initially declared agents are:

| ID | Kind / role |
|---|---|
| 1 | gamma — source trigger |
| 2 | gamma/delta — independently variable A |
| 3 | gamma — receiving gate |
| 4 | delta — surviving register |
| 5 | delta — sender helper |
| 6 | gamma/delta — independently variable B |
| 7 | delta — sender relay |
| 8 | gamma — sender relay |
| 9 | gamma — receiver's default marker / normalization helper |

The initial sender uses all of the G-050 edges **except** its old
`(3,1)–(4,1)` register link. The replacement receiver subnetwork has two
edges: `(3,2)–(9,0)` and `(4,1)–(9,2)`; variant **B** additionally has
`(3,1)–(9,1)`. A and B therefore contain **10 and 11 original wires**,
respectively. Both have exactly **one initial active pair**, agents `(1,2)`.
All four input worlds use precisely the same wiring within each variant,
changing only the symbols assigned to agents 2 and 6.

The initial register readout is identical in all input worlds:
`{"status":"linked","symbol":"gamma","peer_port":2}`. It is a
pre-existing default-one marker, not a computed result.

## Exact observation protocol

Let `T(u) = token(u,(4,1))` and treat gamma as Boolean one and delta as zero.
The circuit implements:

\[
T_{A,B}=\begin{cases}
  (\mathrm{linked},\delta,\mathrm{principal}) & A=B=\gamma\\
  (\mathrm{linked},\gamma,\mathrm{auxiliary\ 2}) & \mathrm{otherwise}.
\end{cases}
\]

| A | B | Expected NAND | Variant A original and severed | Variant B original and severed |
|---|---|---:|---|---|
| gamma | gamma | 0 | linked delta at principal | linked delta at principal |
| gamma | delta | 1 | linked gamma at aux-2 | linked gamma at aux-2 |
| delta | gamma | 1 | linked gamma at aux-2 | linked gamma at aux-2 |
| delta | delta | 1 | linked gamma at aux-2 | linked gamma at aux-2 |

The gamma output remains a readout of original agent 9. In the GG branch,
agent 9's initial output role is replaced by a new delta principal through
native rewrites. This is a **conditional overwrite**, not fabrication of two
identically shaped, native-born outgoing carriers. That asymmetry is
important for composition.

## Experiment design and causal controls

For each of the two variants and four input words, construct two identical
initial universes. Run one using only native interactions. In the second,
intercept the single first recipient interaction: independently detach the
two `carrier.aux` wires by an explicit host modification, then allow native
rewrites to continue. Compare *complete readout token dictionaries* after
quiescence. All eight native/counterfactual pairs agree exactly, although
**their complete terminal graph hashes are different**.

All first recipient partners are native-born, and both their auxiliary ports
are occupied before the intervention. Without the source pair `(1,2)` at
initialization there are no rewrites and the output stays at the default
linked-gamma observation. This is a necessary negative control for the
active GG-to-delta overwrite.

The G-053 baseline/counterfactual archive contains **147 native rewrites**.
Independent verification reconstructs the 16 original worlds, separately
reproduces the explicit host cuts, replays every original rewrite, checks
agent birth ancestry, rule names, active-pair parents, and before/after graph
hashes, and compares the resulting terminal state exactly to the archive.

### Scheduling and identifier invariance

There were **384 additional scheduling/relabeling comparisons**: both
receiver variants × four inputs × three schedulers × 16 identifier
permutations. The complete register observation passed all 384 cases.
These finite observations are not a proof of global confluence.

### Sender-context stress tests

To check that the normalizer is not being overgeneralized, each receiver was
also initialized under **10 sender contexts**: unchanged, or one extra
epsilon/gamma/delta agent attached to one of three initially free sender
auxiliary ports `(7,1)`, `(8,1)`, `(8,2)`. This totals **80 independent
native-versus-severed world comparisons**.

- **76/80** gave the same complete terminal register observation between
  the native baseline and auxiliary-disconnect counterfactual.
- **4/80** differed: both receiver variants in the **GD** branch when an
  initial epsilon or gamma was attached at sender auxiliary port `(8,1)`.
- The other tested decorations, including those at `(7,1)` and `(8,2)`,
  preserved equality.

Thus **arbitrary sender-context independence is false for this construction**.
The port-level counterexamples are included, not filtered out of the release.

### Restricted local search

A separate deterministic enumeration studied **2,112 nominal local receiver
configurations** in the G-050 sender family. This family fixes the two
normalizer wires above and explores receiver and register kinds, one optional
extra agent, and zero to two additional local wires. Duplicate/no-op
spectator designs are not quotient-reduced; the search is *complete only over
its stated generator*, not over arbitrary interaction nets.

| Screen measure | Count |
|---|---:|
| Nominal candidates enumerated | 2,112 |
| Valid, completed four-input original/control comparisons | 1,916 |
| Exact register-observation invariant for four inputs | 418 |
| Surviving linked, symbol-correct NAND receivers | 364 |
| These NAND receivers with both output values at principal ports | **0** |
| These NAND receivers with native-born terminal peers in both output values | **0** |
| These NAND receivers with both terminal peers' auxiliaries free | **0** |

A zero in this restricted screen is **not an impossibility theorem** about
interaction-combinator universes or larger message normalizers.

## Resource accounting

The base construction contains nine agents and 10 (variant A) or 11
(variant B) wires, with finite per-run `fuel=180` and `capacity=256`.
The native protocol needs no runtime host allocation or connection. The
explicit intervention creates no agents or connections but removes two
wires at the moment of receipt. Scheduler choice and readout remain host
responsibilities. No input arrives from outside the initial universe.

| Input | Native rewrites, A | Cut-control rewrites, A | Native rewrites, B | Cut-control rewrites, B |
|---|---:|---:|---:|---:|
| GG | 12 | 8 | 14 | 9 |
| GD | 4 | 4 | 4 | 4 |
| DG | 14 | 14 | 14 | 14 |
| DD | 8 | 8 | 8 | 8 |

## Limitations and next experiment

1. **Observable equivalence is weaker than detached packet equivalence**.
   Gamma and delta use different terminal peer-port conventions, and the
   gamma marker is preconstructed.
2. The auxiliary-connection deletion is **not native**; the real native-only
   baseline still carries upstream physical wiring.
3. At least two sender-context modifications defeat this construction.
4. Two recipient variants are related; each is not an independently reusable
   implementation of G-050 NAND. No serial XOR experiment is claimed.
5. All evidence is finite and bounded, with no self-renewing allocation,
   independent entropy, or autonomous logical service demonstrated.

**Proposed G-054:** Discover a local *physical* normalization gadget that
produces an output with a uniform principal-port binary interface in both
symbol branches. The decisive test must use native rewrites for garbage
separation, verify independence from at least two differently constructed
senders, and then feed the result into a separate gate with no shared
auxiliary routes.
