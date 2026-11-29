# Genesis G-018 — Four consecutive responses from a persistent two-port receiver

**Date:** 2026-11-22  
**Status:** executed with reproducible native traces and stated sampling limits  
**Baseline:** Genesis 0.17 — all inherited Python sources unchanged  
**Physics:** gamma, delta, epsilon; exactly six founding native rewrite rules

## Scientific question

Can an existing Genesis receiver register at least three consecutive,
input-dependent **native transformations** in the same never-reset world,
without external repair or changing its identity?

G-017 showed two changes on one output port before a principal-ended terminal
connection locked that port. G-018 tests a larger **fixed two-port readout**:
port 1 and port 2 of the **same receiving agent**. The receiver is selected
before the first input; neither readout port is reselected between rounds.

## Method

Random nets with 9 or 13 initial agents (plus potentially created agents from
prequiescence) are evolved to normal form. Eligible worlds must have an
auxiliary-to-auxiliary receiver connection and a reachable free gamma principal.
A fixed, purely geometrical input policy connects externally supplied delta
agents to the **nearest available gamma principal** in the same graph component.
After each attachment, the original six rewrite rules run to normal form.
The output is a read-only pair of native receiver-port tokens: each neighboring
agent's symbol and its attached port index.

A round qualifies only if the same receiver survives, neither external
attachment directly changes the observed output, and at least one original-law
rewrite changes that receiver output during that round. A complete candidate
must qualify for four successive delta rounds in the *same world*. Each round
also has gamma and epsilon alternatives from the exact pre-round world and a
no-input, initially quiescent comparison. This tests specific input dependence,
not multi-symbol general-purpose messaging.

Two holdout generator ranges (starting at seed indices 25,000) are disjoint
from the exploration generator indices (starting at 8,192). Independent control
screens compare a single output port and a farthest-source protocol. The study
was exploratory in its choices of source policy and two-port readout; the
holdout is a subsequent check of that selected protocol, not an untouched
preregistration of all hypotheses.

## Complete fixed-family search

| Screen | Generated | Eligible | Four changed rounds, same receiver |
|---|---:|---:|---:|
| 13-agent exploration, nearest, two ports | 2,048 | 1,576 | **2** |
| 13-agent holdout, nearest, two ports | 2,048 | 1,542 | 0 |
| 9-agent exploration, nearest, two ports | 2,048 | 1,346 | 0 |
| 9-agent holdout, nearest, two ports | 2,048 | 1,358 | **2** |
| 13-agent comparison, nearest, single port | 2,048 | 1,576 | 0 |
| 13-agent comparison, farthest, two ports | 2,048 | 1,576 | 0 |

**Totals:** 12,288 protocol trials across six screens; 8,192 of these use the
chosen dual-port nearest-source protocol (4,096 exploration; 4,096 holdout).
Four apparent four-round witnesses passed the strict native-change and
same-receiver criteria. **Three** pass all sampled numeric-ID relabelings; the
fourth is sensitive to tie-breaking by numeric agent ID. These are counts of
selected configurations in a restricted generator family, not probability
estimates of spontaneous communication or independent physical mechanisms.

## Four controlled witnesses

| Seed index | Generator agents | Delta output changes | Native rewrites in rounds 1–4 | ID relabelings preserving six-round readout |
|---|---:|---:|---|---:|
| 8764 | 13 | 4 | 2, 1, 2, 1 | **64/64** |
| 10097 | 13 | 4 | 2, 1, 2, 1 | **64/64** |
| 25985 | 9 | 4 | 2, 1, 2, 1 | **64/64** |
| 26171 | 9 | 4 | 2, 1, 2, 1 | **32/64** |

For each of these 16 pulse positions, the actual delta-input output differs
from outputs after the alternative gamma and epsilon inputs, starting from the
same immediately preceding world state. The receiver survives all pulses.
The no-input control remains quiescent. Across the four candidates, sampled
minimum-ID, maximum-ID, and eight random scheduling seeds yield the same
six-round output sequence (10/10 tested schedule cases each).

The actual four sequential outputs are **two-port token vectors**, not four
independent changing signal symbols. The experimenter externally supplies
four identical *delta* input symbols. In three robust witnesses, all four
changes are independent of the 64 tested node renumberings; the fourth
witness does not satisfy that invariance. There is no claim of an arbitrary
symbol-to-symbol transmission protocol.

### Receiver saturation

Each candidate still accepts a fifth and a sixth externally introduced delta.
Those last two inputs cause one lawful rewrite per pulse, **but zero receiver
output changes**. By the end of the fourth pulse, both receiver auxiliary
ports are wired to principal ports of delta nodes. Under the conditional
port-lock lemma from G-017, those connections cannot change through native
rewrites while the receiver survives and there are no external graph edits.

The observed four-response capacity therefore depends on having **two** ports
which become terminal-locked at different moments. This is not an eternally
regenerating channel; it is a larger finite-state readout with eventual
saturation. This geometry suggests a limited native multi-port signal-storage
mechanism, not an autonomous communicating entity.

## Integrity and controls

`g018_event_archive.json` contains four independent event histories and hashes
for every external attachment and original-law transformation: **56 entries**
(24 external input attachments and 32 native rewrites), spanning **24 total
input rounds**. The independent verifier reconstructs each postquiescent
initial graph, checks the nearest-source policy and min-ID native scheduler,
re-executes every rule, checks exact state hashes, and rejects modified entries
or final states. Eight original controls are not counted as separate worlds;
counterfactual results are archived with each witness.

`g018_source_manifest.json` independently hashes every inherited Python
module against the source ZIP from Seed 0.17. The founding kernel digest is
`67ae1afcbac32ca8d6422c95c331dfda5bba367cda8d6d4cfd2b85b9cec1ace2`.
Source-invariance means inherited *code* is untouched, not that the
experimental input harness forms part of the founding laws.

## Conclusion and G-019 hypothesis

**Established:** Under the fixed experimental protocol, a surviving two-port
receiver can exhibit four sequential, resource-dependent native output changes
without resetting its world. Three selected witnesses are robust to 64 sampled
ID renumberings each. A fourth is sensitive to source-selection ties.

**Not established:** a single-port three/four-message channel; indefinite
receiver reuse; automatic unlocking of principal-terminal connections;
autonomous input capture; multi-symbol sequential encoding; self-repair;
intelligence; independent mathematical inhabitants.

**G-019:** Rather than adding more externally observed ports indefinitely,
search for an original-law structure capable of preserving or renewing at least
one nonterminal output connection after four messages. Require a fixed receiver,
seven or more controlled pulses, no special reset edits, no numeric-ID-dependent
source choices, and proof of material participation. Compare single and
multi-port geometries and predeclare holdout criteria.
