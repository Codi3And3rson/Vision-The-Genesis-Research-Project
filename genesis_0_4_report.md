# GENESIS G-004 — Operational Function and Material Loss

**Research status:** A measurable input/output response has been reproduced in a short, selected interaction-combinator net. Material-loss robustness was observed, but autonomous repair and functional recovery after a demonstrated functional failure were **not** established.

## Experimental setup

The original graph rewriting kernel is unchanged. The external experiment seeds 200 eight-agent random port graphs (`open_probability=0.45`), evaluates up to 20 separated input/output port pairs each, connects a gamma, delta, or epsilon stimulus to the input, executes up to 24 lawful rewrites, and inspects an independently designated output port. Search criteria include distance >=2 edges between input and output nodes, observable input discrimination, at least one surviving output, and preference for matching minimum-ID versus maximum-ID scheduling results.

## Observations

- Initial graphs evaluated: **200**.
- Port-pair assays: **2,334**.
- Pairs showing operational input/output discrimination: **46**.
- Selected witness: seed **121**, initial **8 agents**, input port `[4,0]`, output port `[5,1]`.
- Minimum-ID and maximum-ID schedulers agree at the 24-rewrite observation: gamma and delta leave `['present','delta',1,null]`, epsilon yields `['lost']`.
- All three selected stimulus branches advanced 24 rewrites and their archived histories independently replay verified.
- External removal of one of six non-interface nodes was screened. **Five of six** removals preserved the selected input/output mapping; **one changed the mapping**.

## What this means, and what it does not

There is a causal, experimentally probed input/output distinction under the specified readout conditions. This is a much narrower observation than an organism preserving a useful function after losing a critical component. Many removable nodes may not be necessary for the measured output. The epsilon stimulus also destroys the monitored output node, so the observed discrimination is not yet evidence of a reusable logical gate operating within a persistent body.

No component was demonstrated to regenerate. The test does not demonstrate self-maintenance, metabolism, reproduction, or life; no self-originating input production is observed.

## Next falsifiable experiment: G-005

1. Identify a structure with a repeatable input/output task across multiple observation horizons and random scheduling orders.
2. Pre-register a core component whose removal **does** abolish that task.
3. Supply a separate finite mathematical resource reservoir using only ordinary combinator ports, without a repair opcode.
4. Observe whether lawful local rewrites regenerate **task performance** after an initially measured loss.
5. Require repeated repair under new perturbations and independent archive replay, compared with controls. A null result is scientifically informative.

Do not conflate retention after an irrelevant deletion with recovery after critical damage.
