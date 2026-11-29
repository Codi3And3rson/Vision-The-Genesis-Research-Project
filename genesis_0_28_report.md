# Genesis G-028 — Output-Preserving Handoff

**Result:** The full objective was **not met**. We verified a bounded obstruction for handoff built around six retained G-027 one-use mutable decoders: no tested three-agent second packet produced an input-distinguishing, changeable receiver response for **all four** two-message gamma/delta sequences at one fixed second gate. The original six Genesis rewrites remain unchanged.

## Predeclared objectives and controlled relaxation

The intended target combines (i) distinguishable gamma/delta outputs from the first message, (ii) native exposure of the *same next gate* regardless of which first symbol arrived, (iii) distinct second-message outputs for both second symbols after either prefix, (iv) the original surviving receiver and mutable output, and (v) a single physical input dock with no host-selected internal destinations.

To isolate the handoff problem, this release tests a **weaker**, explicitly labeled interface. The first packet enters at the G-027 gate; the second packet enters a single other gate **selected once at circuit-design time**, never based on the first message. The two gates do not occupy a verified common spatial dock. Failure in this bounded, relaxed circuit family does **not** rule out more complex circuits, larger packets, or genuine fixed-dock implementations.

## Actual experiments

The baseline data are the **six retained** G-027 witnesses from three original cohorts (these are not all seven successful G-027 designs). Each retains the same existing decoder and native-law gamma/delta response after one message. Both states are quiescent before the second message.

For each retained witness, the program searches every free-principal second-gate candidate with matching symbol in the two first-message branches. It excludes the receiver itself. The candidate gate does not change with the first input. Next it enumerates **6,876** three-agent second-packet designs per candidate: gamma/delta input agent, helper and neutral symbols from gamma/delta/epsilon, and every declared partial port matching among eight possible auxiliary/helper ports. Invalid ports, premature active internal pairs, nonlinear rewrites, and nonquiescent results are rejected.

Every valid design is exercised on the four words **GG, GD, DG, DD**, in the same continuous state after the first message. The host changes no receiver wire directly: only native rewrites can change the observed output.

| Metric | Result |
|---|---:|
| Retained first-stage decoder witnesses | 6 |
| Candidate fixed second gates | 15 |
| Persistent gate candidates known before first input | 14 |
| Gate candidates only matching by newly assigned numeric ID | 1 |
| Persistent gate/packet designs | 96,264 |
| Numeric-only gate/packet designs (excluded from stronger gate claims) | 6,876 |
| **Total designs** | **103,140** |
| Four-word evaluations represented | 412,560 |
| Valid four-word evaluations, persistent gates | 42,312 |
| Receiver remains mutable for all four words, persistent gates | 33,240 |
| Receiver **changes** for all four words, persistent gates | **0** |
| Four-word receiver changes, numeric-only candidate | 2,217 |
| Four-word changes **and** mutable output, numeric-only candidate | **0** |
| Fully decoded, output-preserving two-message handoffs | **0** |
| Persistent second gates newly exposed by first message | **0** |

These counts come from executing G-028's local scripts; they are **bounded search measurements**, not global impossibility results.

### Important provenance exclusion

One G-027 holdout witness contains an agent numbered `12` with a free principal port in both first-input outcomes, although agent `12` did not exist in the starting graph. In the gamma outcome the ID comes from an early gamma–delta commutation; in the delta outcome, the ID is assigned by a **different** commutation after an initial delta–delta annihilation. Identical numeric labels in two independently evolved branches are **not evidence of the same surviving material or the same physical location**. This candidate is reported in a distinct `numeric_only_` category and cannot establish branch-independent native gate renewal.

### Selected failure witnesses, replayed

The original selected G-027 ten-agent decoder has a gamma-versus-delta first-output distinction. The second input is a looped gamma or delta agent attached to one fixed candidate principal port, plus two unused neutral packet agents; these are an especially simple member of the enumerated family.

| Second gate | GG | GD | DG | DD |
|---|---|---|---|---|
| Agent 8, initially free delta principal | Receiver unchanged, mutable | Unchanged, mutable | Unchanged, mutable | Unchanged, mutable |
| Agent 10, initially free gamma principal | Receiver changes, mutable | Receiver changes, **locks** | Unchanged, mutable | Unchanged, mutable |

In a matching no-second-contact control, packet preparation alone causes **zero** native rewrites. The archived event histories explicitly separate the first G-027 input, the second externally supplied packet, and every original-law rewrite. All selected histories can be reproduced from their saved states and per-step hashes.

## General native-law constraint: inertia of a free principal

**Conditional lemma.** In a native Genesis rewrite, if an agent survives the rewrite and its principal port was free immediately before it, that principal port remains free immediately afterward.

**Why:** the rewrite consumes only the two agents joined at principal ports. It reconnects the consumed agents' attached auxiliary boundary endpoints and may create new agents. A surviving, free principal has no incident edge into that boundary, and the native rewrite contains no operation for attaching a wire to an unrelated free port. External contact is explicitly excluded from the lemma. A *blocked* gate's principal can become free when its previous connection is rewritten; this is how G-024's protection-caps work. The lemma therefore does not rule out the G-028 objective in general; it clarifies why all fourteen originally free candidate gates do not constitute native renewal.

An executable regression test checks this invariant across rewrites on generated legal graphs. This augments—not replaces—the argument from the exact rewrite implementation.

## Verification and limitations

- Original `genesis_kernel.py` and `genesis_explorer.py` SHA-256 values are pinned, and all 89 Seed 0.27 Python sources file is checked against its original bytes.
- Independent replay covers the two original gamma/delta first-stage histories, eight looped second-packet histories, and four no-second-contact controls.
- The exhaustive claim is limited to the **declared three-agent packet family at the 14 persistent gates**, with a separately labeled exploratory numeric-only candidate. The underlying G-027 witness search distribution is not exhaustive.
- No autonomous gate creation, one-dock universal binary interface, repeated error-free messages, self-maintenance, or life was demonstrated.
- The initial gate and second gate are distinct, so even a hypothetical success of this screen would require a further fixed-dock test.

## Next hypothesis — G-029: Branch-independent protected gate release

Build a *blocked* second gate whose principal is connected to a removable protection pair **before** the first input. Search for a lawful causal path that triggers release after **either** gamma or delta first-input decoding, without externally selecting which branch to activate. Require an unambiguous spatial dock, the same output observer, complete GG/GD/DG/DD truth table, and source/provenance-aware resource accounting. A successful result must be verified under relabeling, scheduling variation, cut/no-contact controls, and event replay.

## Reproduction

```bash
python g028_handoff.py run
python g028_handoff.py verify-archive
python g028_handoff.py verify
python -m unittest -q test_g028
python -m unittest -q
python g028_verify_package.py
```

The detailed structured evidence is in `g028_results.json`; all additions are separate from the founding physics.
