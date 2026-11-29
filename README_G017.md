# Genesis Seed 0.17 — G-017 Regenerative Input Capacity and Two-Response Port Readout

The founding three symbols, arities, and six rewrite laws are unchanged. The
G-016 one-use relay is the baseline. G-017 separates **native creation of free
input sites** from **delivery of distinct messages to a persistent receiver**.

## Reproduce

Python 3.11+ (standard library only):

```powershell
python -m unittest -q
python g017_verify.py verify
python g017_archive.py verify
```

Quicker integrity and event-replay audit (does not rerun the full randomized
candidate screen):

```powershell
python g017_verify.py verify --fast
```

New screens can be produced without modifying the bundled evidence:

```powershell
python g017_screen.py screen --start 8192 --n 512 --output independent_g017.json
python g017_screen.py verify --start 8192 --n 512 --output independent_g017.json
```

## Experiment A: input-site renewal, NOT channel regeneration

`g017_channel.py` starts with the same four-gamma relay and delta receiving
anchor from G-016. A controlled experimenter introduces a delta agent to a free
gamma principal port. A *predeclared geometric policy* chooses the free gamma
principal in the receiver's connected component farthest from the receiver.
The harness does **not** repair a wire, replace the source, clear the output,
or choose an input site by predicting the output. It DOES introduce each input;
this is not autonomous feeding.

Each delta input causes four native gamma–delta commutations. These reactions
create new gamma agents with free principal ports and consume the previous
source. One continuous world accepts 32 such pulses, performs 128 native
rewrites, and ends with 33 free gamma input sites (one initially). The world
grows from 5 to 293 agents, using a 512-agent host capacity and 1,000 native
rewrite fuel units. This is a finite, resource-consuming observation, not
unbounded autonomous growth.

The same existing receiver changes on the **first** delta input only. Its
auxiliary port then connects to a delta's **principal** port, which remains
immutable under native rewrites as long as the receiver survives. The experiment
therefore shows new input sites without a reusable receiver channel.

Controls: no input (zero rewrites), epsilon input (one pulse; no new gamma input
sites), gamma input (four finite pulses; eventual exhaustion), max-ID and eight
random scheduling seeds, and 64 initial graph-ID relabelings.

## Structural theorem for this receiver geometry

**Conditional port-lock lemma.** In an interaction combinator net, if an
existing agent R's auxiliary port is wired to an agent T's principal port,
then its linked peer symbol and peer port cannot change under the six native
rewrite rules **while R survives and the connection is not externally edited**.

Why: interactions occur only between two principal-connected agents. T cannot
be the member of any active pair because its principal is occupied by R's
auxiliary. Neither T nor the port edge can be altered by a rewrite that does
not consume R. If R is consumed, this violates the fixed-receiver requirement.

The lemma **does not** prohibit channels with aux-to-aux readouts, receiver
replacement, evolving boundary definitions, or experimental new contact laws.
`g017_lemma.json` enumerates all 18 small rule/terminal-type combinations as
regression cases; the proof itself is the local argument above.

## Experiment B: new short-lived two-response receiver pathways

`g017_screen.py` tests two nonoverlapping, fixed ranges of 512 generator seeds:
0–511 and 2048–2559 (offset inside `random_net` is 50,000). Each nine-agent
candidate first evolves to quiescence under original native rules. A
predeclared output rule chooses the first existing auxiliary-to-auxiliary
connection whose component has a free gamma principal. Three successive delta
inputs are supplied in the SAME world, with no reset. No-input controls remain
quiescent, and gamma and epsilon alternative inputs are tested on clones of the
state *immediately before each input*.

Across 1,024 generated seeds, 695 passed eligibility. Three showed two output
changes. One lost its receiver, so is not a qualifying fixed-receiver channel.
Two candidates (63 and 2391) retained the same receiver, distinguished delta
from both alternative symbols for two consecutive rounds, and then ceased
changing it in round three. The second response creates a principal-terminated
connection, exactly the lock described by the lemma. Both selected candidates
passed 32 sampled ID relabelings each.

This is a **two-response native readout** with external input supply, not a
self-delimiting protocol, autonomous communication, or a regenerating receiver.
The selected sample is small and the generator and readout-selection rules are
biased; zero three-response cases in this sample is not a general impossibility
proof.

## Evidentiary artifacts

- `g017_panel.json`, `g017_32_pulses.json`: controlled source-renewal and
  no-input/other-symbol controls.
- `g017_exploration.json`, `g017_holdout.json`: complete generator screen rows.
- `g017_candidate_witnesses.json`: full state traces and input counterfactuals.
- `g017_lemma.json`: 18 finite cases for the conditional port-lock statement.
- `g017_worlds.sqlite`, `g017_witness.json`: six hash-linked event journals.
  The verifier regenerates each initial condition and independently replays
  **every** external input and native rewrite, including two random witnesses.
- `SOURCE_INTEGRITY_0_17.txt`, `g017_manifest.json`, `SHA256SUMS.txt`: file
  integrity and unchanged inherited source evidence.

**Limit:** These are simulations of known interaction-combinator physics with
host-side resource injection, scheduling, finite capacities, and selected
readouts. There is no demonstrated organism, self-maintenance, or neural-model
inheritance.
