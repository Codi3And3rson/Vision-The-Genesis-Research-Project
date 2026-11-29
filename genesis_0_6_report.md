# GENESIS G-006 — Independent Contact Physics vs. Closed Interaction Nets

**Date:** 2026-11-22  
**Status:** Completed, independently replay-verified **limited positive result for contact**, negative result for recovery of the selected G-004 task.  
**Research question:** Is the inability of disconnected combinator components to encounter one another a meaningful restriction on Genesis's accessible configurations? Does adding a generic local-contact law suffice for useful functional recovery?

## 1. Scientific setup

**H0 — Closed interaction nets.** The original three Lafont interaction-combinator agents and six local rewrites, unchanged. Separate components cannot merge through rewrites. A shared spatial diffusion model is computed for experimental parity but cannot attach ports.

**H1 — Hypothetical contact physics.** The exact same combinators, rewrites, initial graphs, spatial coordinates, movement rule, and energy budget as H0, plus **one generic environmental contact operation**:

> At each encounter epoch, each connected component makes a seeded local movement of -1, 0, or +1 lattice cell on a finite one-dimensional ring. If two graph components occupy the same cell, the lexicographically first pair of *free ports belonging to different components* becomes connected. The rule does not inspect symbolic type, organism labels, damage, or target function. Every encounter epoch consumes one fuel unit, whether or not it creates an edge.

This is not an interaction-combinator theorem or an undiscovered law of the original universe. It is an explicit new-physics hypothesis. The deterministic lowest-ID/free-port tie-break can bias results; a randomized/ID-invariant policy is a future control. Local motion is also an explicit environment assumption, shared by both arms; this study isolates the effect of attaching the contact edge.

## 2. Initial conditions and measurement

Starting graph: the eight-agent G-004 function witness, with **critical node 3 deleted**. Before contact, the designated input node 4 and output node 5 are disconnected; the original gamma/delta-versus-epsilon output-presence discrimination is lost. A second group receives an independently generated four-agent *unconnected* resource graph. Resource graphs are prepared externally as initial conditions, not by inhabitant construction.

Each lattice density runs 24 fixed PRNG seeds at each of two reservoir sizes (zero or four additional agents), for **48 paired H0/H1 trials**. Each branch gets up to 48 encounter epochs, interleaved with at most one native combinator rewrite per epoch. Outcomes at epochs 0, 12, 24, and 48 include new inter-component contacts, input/output connectivity, availability of the original probe interface, and the old G-004 functional readout.

Two independently recorded conditions were tested:

| Lattice size | H0 contacts | H1 trials with contact | H1 new contact edges | H1 input/output connected at checkpoint | G-004 function recovered |
|---|---:|---:|---:|---:|---:|
| 7 cells | 0 | 48/48 | **154** | **1/48** | **0/48** |
| 31 cells | 0 | 40/48 | **68** | **0/48** | **0/48** |
| **Both** | **0** | **88/96** | **222** | **1/96** | **0/96** |

All numerical outcomes are under the explicitly declared bounded environment, seed selection, scheduling, and observation protocol. The paired trials are not independent samples of all possible contact universes.

## 3. The narrow result

**H1 does something H0 provably cannot:** it introduces an edge between previously independent connected components. This increases accessible graph topologies relative to the original six closed rewriting rules.

A separate controlled positive test places an isolated gamma and delta agent in the same cell, both with free principal ports. H1 connects them and the unchanged native `gamma-delta` rule then turns their two agents into four. H0 leaves them disconnected. This establishes a concrete route from inter-component contact to subsequent native computation, not just static wiring.

The 7-cell lattice produced one input/output **connectivity** restoration (four-agent resource group, seed 14, epoch 48). That world had **103 agents** at checkpoint 48 and the original probe interface was **not available**, so **it was not functional recovery**, evidence of bounded stability, or evidence of self-repair. No chosen source function returned in either lattice setting. Increased space also reduced collision frequency, as expected for encounter-based dynamics.

## 4. Controls and verification

- Closed H0 and contact H1 begin with identical graphs and identical component coordinates; only the permission to attach ports differs.
- Negative control: separated, nonmoving components remain disconnected.
- Negative control: collocated components with no free ports cannot form a new edge.
- Positive control: all nine elementary symbol pairs can contact; no special repair or reproduction symbol is privileged.
- Contact, movement, and native rewrites charge fuel. New agents created by native rewrites inherit the physical cell of the consumed pair.
- Hash-linked SQLite event archives store and **independently recompute** every encounter and combinator rewrite, including environmental motion and contact selection.
- Both experiment reports are independently recomputed on verification; tampered transitions and altered report summaries are rejected.
- **62/62 automated tests passed**, including all 47 earlier tests.
- The original G-005 source files (`genesis_kernel.py`, `genesis_explorer.py`, `genesis_resilience.py`, `genesis_functional.py`, and `genesis_recovery.py`) remain byte-for-byte unchanged.

### Replay commands

```powershell
cd C:\Users\Andersons\Desktop\genesis_seed_0_6
python -m unittest -v
python genesis_contact.py verify --source functional_report.json --report contact_report.json --db contact_world.sqlite
python genesis_contact.py verify --source functional_report.json --report contact_sparse_report.json --db contact_sparse_world.sqlite
```

To run independently without overwriting evidence:

```powershell
python genesis_contact.py experiment --report my_contact.json --db my_contact.sqlite --seeds 24 --epochs 48 --cells 7
```

## 5. Interpretation

**Established by the G-006 experiments:** adding an explicitly declared, type-neutral spatial contact rule allows disconnected graph components to become connected and enables native interaction-combinator computation after such contact. This capability is unavailable through closed native rewrites. The actual contact frequency depends on spatial assumptions.

**Not established:** autonomous resource harvesting, reconstruction of a damaged component, recovery of the original function, self-maintenance, bounded growth, reproduction, intelligence, mathematical life, or necessity/minimality of this particular contact law.

The experiment should therefore be reported as a **new encounter mechanism**, not a repaired organism. It is possible that a different foundation—with preconnected resources, mobile constructors, complementary port selection, or another small interaction chemistry—could support the desired behavior with a different law budget.

## 6. Next falsifiable experiment: G-007 — Material Transfer and Function Under Contact

Measure a genuinely *reusable* input/output computation (ideally on an interface available over repeated pulses), then require a component-separated structure to obtain external material and resume the computation. Contact is necessary for some experimental setups but not demonstrably sufficient. Advance by testing:

1. **One or more persistent, non-destructive port functions**, not the old one-shot output-node survival assay.
2. **Native cross-origin transformations**, tracking whether resources attached by contact become causally active in the target's subsequent computation rather than just forming an edge.
3. **Selection-free contact controls** with randomized ports, ID permutations, and multi-seed diffusion policies to remove the current lexicographic advantage.
4. **Resource accounting and boundedness**, so runaway node generation cannot count as maintenance.
5. **Material-loss control versus mere connectivity**, requiring regained operation after actual degradation, ideally across repeated challenges.

Preserve both H0 and H1 as separate formal hypotheses, rather than silently promoting the contact conjecture to the original Genesis laws. Failures and negative evidence remain part of the research archive.
