# Genesis G-017 — Input-Site Renewal, Port Locking, and Two-Response Receivers

**Date:** 2026-11-22  
**Status:** Completed and machine-reproducible, within stated sampling limits  
**Baseline:** Genesis Seed 0.16  
**Original physics:** unchanged gamma, delta, epsilon agents; six native rewrite rules

## Scientific question

Can a communication structure regenerate its capacity to process repeated inputs
while preserving the **same receiver**, without a programmed repair operation?

We made separate predictions about (i) regenerating **free source sites**, and
(ii) resetting an **already delivered terminal output**. They are not equivalent.

## G-017A — Native renewal of source sites

Initial state is exactly the G-016 four-hop gamma relay with a stable delta
receiver. The world is initially quiescent. An external delta agent is attached
to an existing free gamma principal, and then native rewrites run to quiescence.
For later pulses, a predeclared policy attaches a new delta to the **farthest
connected free gamma principal**; no sources are externally repaired. This
policy is an experimental targeting choice, not autonomous material capture.

| Arm | Pulses completed | Native rewrites | Final free gamma sources | Output port changes |
|---|---:|---:|---:|---:|
| Delta, minimum-ID, 16 rounds | 16 | 64 | 17 | 1 |
| Delta, maximum-ID, 16 rounds | 16 | 64 | 17 | 1 |
| Delta, minimum-ID, 32 rounds | 32 | 128 | 33 | 1 |
| Epsilon, attempted 16 | 1 | 4 | 0 | 1 |
| Gamma, attempted 16 | 4 | 4 | 0 | 1 |
| No input | 0 | 0 | 1 | 0 |

The 32-delta world contains 293 agents after starting with five. Each pulse
introduces **one external delta** and triggers four `gamma-delta` rewrites,
creating two net additional agents per rewrite. Growth is consequently
5 + 32 × (1 + 4 × 2) = 293 agents under the specified finite budget.
This is NOT growth from no resources, nor indefinite activity.

The receiver changes exactly once: on the first delta. Thereafter its token
remains a delta with `peer_port: 0`, even as new gamma input sites appear and
further native rewrites execute. Every source used in these rounds is consumed.

## G-017B — A local conditional impossibility

Let R be an agent that must retain its identity, and let the monitored auxiliary
port `(R,p)` with `p > 0` be attached to `(T,0)` — the *principal* of another
agent T. In an interaction-combinator system, a native rewrite is possible only
for two agents linked **principal to principal**. T has no such link because
`(T,0)` is already connected to `(R,p)`. Its other ports cannot independently
cause T to be rewritten. The connection can be changed by rewriting R itself,
but that consumes R and violates the fixed-receiver requirement. Other native
rewrites preserve this connection.

**Therefore a terminal principal-terminated token is write-once at that
particular persistent receiver auxiliary port.** This conclusion holds until
external graph editing or destruction of R, and does not assert impossibility
of all forms of communication in the universe. Eighteen generated cases test
all six unordered rule pairs against gamma/delta/epsilon terminal types.

## G-017C — New random-substrate short-lived receivers

To avoid relying only on the engineered G-016 relay, we searched two
nonoverlapping cohorts of nine-agent random nets. All eligible worlds were
first evolved to quiescence; then an aux-to-aux receiver port and a connected
free gamma principal were selected by fixed rules. Three delta agents were
supplied, one per round, without resetting the evolving world.

| Measurement | Exploration | Holdout | Combined |
|---|---:|---:|---:|
| Generated initial conditions | 512 | 512 | 1,024 |
| Eligible prequiesced worlds | 349 | 346 | 695 |
| At least one receiver change | 176 | 167 | 343 |
| Two receiver changes | 2 | 1 | 3 |
| Three receiver changes | 0 | 0 | 0 |
| Two changes **with same receiver surviving** | 1 | 1 | **2** |

The two sustained-endpoint candidates are **63** and **2391**. Both produce
an aux-to-aux receiver change on delta round one, a principal-ended delta token
on delta round two, and no change on round three. At the first two checkpoints,
replacing the supplied delta with either gamma or epsilon yields a distinct
receiver token; no-input controls remain inert because the world is quiescent
before injection. The receiver is a persistent original agent and no test
harness action directly edits its output port.

**Excluded candidate 384:** It shows two receiver-state changes but the
receiver is destroyed by the second event. It is not a reusable fixed-receiver
example. All three candidates passed 32 sampled node-ID relabel tests each.

These are short-lived two-response readouts; two input-dependent port changes
are not evidence of a self-encoding protocol or recurrent information system.
The sample was prefiltered toward aux-to-aux outputs and gamma sources, so the
rates must not be generalized to all possible mathematical structures.

## Reproducibility and event audit

`g017_archive.py` provides six event-history worlds: the 16- and 32-pulse delta
relay, gamma and epsilon controls, and both surviving random witnesses. It
hashes each recorded state and event and **recomputes every transition** using
the same original `Universe.rewrite`. External input attachment is recorded
separately from native transformation; the verifier checks that input attachment
uses the predeclared port selection policy and that native rewrites follow the
recorded minimum-ID scheduler. The histories contain 334 entries, including
210 native rewrites and 59 external input attachments. A tampered hash is
correctly rejected in regression testing.

The inherited Python source inventory is checked against Seed 0.16, including
the founding kernel SHA-256
`67ae1afcbac32ca8d6422c95c331dfda5bba367cda8d6d4cfd2b85b9cec1ace2`.

## Interpretation

**Demonstrated:** selected structures generate new connected gamma principal
sites through native gamma–delta commutation, and two randomly generated
structures can produce two successive input-dependent readout changes at one
persistent receiver without state reset.

**Not demonstrated:** a receiver that resets or regenerates after becoming
principal-terminated, three or more successive verified messages, autonomous
input acquisition, environmental self-sufficiency, repair after damage,
self-reproduction, intelligence, or computational life.

## Proposed G-018

Search for a **nonlocking output geometry**: a receiver that stays connected
through auxiliary-to-auxiliary links while its neighbor undergoes native
transformations, and a consistent source-contact boundary that does not rely on
experimenter selection of graph ports. Success requires three successive
input-dependent native changes at the same receiver, functional controls,
reproducible scheduling, and no special reset rule.
