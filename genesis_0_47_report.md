# Genesis Seed 0.47 — G-047: Stable External Identity and Moving Native Interface

## Abstract

**Positive, with a declared environmental extension.** A stable service name can remain constant while the physical gate receiving each new message is consumed and replaced. G-047 implements this by attaching a **host/environment-managed boundary token** to the surviving root of the G-045 finite binary pointer circuit. After every native interaction-combinator rewrite, the adapter inspects **one root wire**, updates a cached target when needed, and connects the next host-manufactured packet at that port. All 256 possible eight-message gamma/delta words are accepted and recovered from eight preconstructed registers. The resulting native Universe states and physical contact targets are **identical to the G-045 host-dereferenced implementation** for all 256 histories. A 64-message mixed-word run accepts all symbols and retains all 64 register bits.

**Negative, without that extension.** The service name and its retargeting are *not primitives* of the original kernel. A frozen-token control fails at the second input because the original physical gate was consumed. G-046's fixed-port noninterference result continues to apply to the stated quiescent-seed, surviving-port protocol. G-047 does **not** solve an autonomous native physical dock, a native external naming service, or unbounded communication. It is a protocol-layer construction which makes the extra environmental capability auditable.

## 1. Exact mechanisms and the three models compared

**A — Strict native-only physical dock.** Port identities are `(agent_id, port_index)`; only six existing native rules operate after contact. G-046 proved a separation lemma for a quiescent seed whose originally free dock owners survive: native packet activity cannot rewrite protected preexisting seed memory through those preserved owners. No stable, memory-writing binary port was found among 15,936 surveyed three-agent packet designs. G-047 does not expand that impossibility claim to arbitrary native computational histories or dynamic interfaces.

**B — External boundary-token service (G-047).** A client submits `(service_name, bit)` with a fixed service name; a non-native adapter handles routing. The adapter is not added to `Universe.agents` or `Universe.wires`. The seed remains G-045's finite, initially quiescent binary pointer chain and write-once registers. The adapter reads the anchored root wire after every native rewrite, follows the changing neighbor's auxiliary port, and caches the neighbor's principal port when free. The host still manufactures a three-agent input packet and physically connects it to the cached gate. The native kernel then executes exactly three rewrites per message.

**C — Moving host contact (G-045).** The original experiment explicitly reads `u.wires[(root,1)]` before each contact, identifies the free gate, constructs an equivalent packet and connects it. It uses the same native circuit as B and reaches exactly the same native state. B moves the lookup from the experiment client/controller into an explicit environment-managed service adapter; it does not eliminate the lookup as a physical computation.

| Capability | A: fixed native dock | B: external token | C: G-045 moving host |
|---|---|---|---|
| One stable client-visible service address | Not a kernel primitive | Yes, outside kernel | No (caller follows gate) |
| Same original physical port at every contact | Required but obstructed in G-046's conditions | No | No |
| New native rewrite law | No | No | No |
| External lookup/selection of physical port | Strictly prohibited | **Adapter selects port** | **Host selects port** |
| Finite binary history recording | Not shown in dock family | Yes | Yes |
| Packet manufacture and contact | Host in experimental protocol | Host/environment | Host |
| Autonomous or self-renewing operation | Not shown | Not shown | Not shown |

## 2. Formal boundary-token transition contract

The experiment explicitly adds an *environmental* state tuple

\[T=(s,r,p,q),\]

where `s` is an opaque fixed service name, `r` is the stable root agent ID chosen at registration, `p` is the peer of the root's auxiliary port 1 (possibly absent), and `q` is the cached receiving principal port (possibly absent). The tuple is maintained **outside** the native Universe state. Registration reads the initial root edge and requires it to reach an available gamma gate.

The unchanged **native** step is `U → R(U)` by one of the six `Universe.rewrite` rules. Only after that step does the new **environment** observer execute:

\[p' = \operatorname{wires}_{R(U)}[(r,1)], \quad
q' = \begin{cases}(p'_0,0),&p'_1=1,\ \operatorname{symbol}(p'_0)=\gamma,\ (p'_0,0)\text{ free};\\
\varnothing,&\text{otherwise.}\end{cases}\]

There is no call to `Universe.connect` during the observer step. At each contact, `resolve(s)` returns the cached `q`, rejects an unknown name or consumed/occupied gate, and the environment performs one actual `Universe.connect((packet_carrier,0),q)` host action. The message packet is identical for gamma and delta except for the selected symbol. Consequently, the external name remains stable although the underlying gate IDs change.

**Intermediate state matters:** on the G-045 geometry's first gamma–gamma rewrite the root temporarily points at an unready intermediate gamma agent. The observer reports no ready port. A second native gamma–gamma rewrite advances it to the next preconstructed gate, restoring readiness. The third native rewrite writes the data register, by gamma–gamma for G and gamma–delta for D. The interface is therefore valid for **quiescent stage boundaries** rather than arbitrary concurrent mid-rewrite delivery.

## 3. Observational equivalence result

**Proposition (finite G-045 seed, explicit adapter).** For a given initial finite G-045 seed, message sequence and deterministic native scheduler, the G-047 adapter protocol and G-045 host-dereference protocol perform the same host packet allocations, the same physical contacts and the same native rewrite sequence; therefore the native Universe states, terminal register vector and consumed-gate sequence are identical.

**Proof sketch by induction over messages.** Both begin from `build(n)` and register/identify the first free gate on the surviving root's auxiliary edge. The token registration is read-only and does not mutate Universe. Suppose both have identical native states at stage `i`. The adapter's most recent observation, after each previous native rewrite, has cached precisely the free principal of the gamma gate reached by `(root,1)`; the G-045 host lookup finds that same port. Both create the same three agents, with the same symbol-dependent third agent, in the same allocation order; both connect the same carrier principal to the same gate principal. The native scheduler then selects identical active pairs in identical states, yielding identical native rewrites. The G-047 observer reads the resulting single root edge but does not modify Universe, so equality persists. Upon quiescence the next gate is ready and the stage's write-once register has the same value. Induction gives the result for each finite accepted history.

This is a semantic equivalence of two **externally routed** protocols, **not** a new native computation theorem. A computed eight-symbol comparison checked all 256 histories, the eight message readouts, the physical target list, per-stage state hashes and the total rewrite/birth count without discrepancies.

## 4. Observed results and resource accounting

| Metric | Eight-message bounded family | Single 64-message mixed run |
|---|---:|---:|
| Histories examined | 256 (all possible) | 1 (alternating GD) |
| Complete histories retained | 256/256 | 64/64 symbols |
| Distinct terminal readouts | 256 | 64-symbol vector |
| Native rewrites | 24 each / 6,144 aggregate | 192 |
| Original prebuilt seed agents | 34 each | 258 |
| Native write-once registers | 8 prebuilt | 64 prebuilt |
| Initial and successor gates | 9 prebuilt | 65 prebuilt |
| Host packet agents allocated | 24 each | 192 |
| Host contact resolutions | 8 each | 64 |
| External root-wire observations | 25 each | 193 |
| Root-peer changes detected by environment | 16 each | 128 |

A second sixteen-message fully archived trace and one eight-message witness contain **72 literal native rewrite events** independently re-executed with the founding kernel. A change in a recorded event hash or host contact target is rejected by the verifier. The previous G-046 release's entire SHA-256 manifest is checked unmodified.

**Capacity accounting:** `build(n)` allocates `4n+2` agents before communication. This includes `n+1` gamma gates, `n` blockers, `n` taps and `n` delta memory registers plus one root. The host manufactures `3n` agents across `n` packets. Gamma–delta native commutation generates four new agents for each D input. This is *finite programmed capacity*, not endogenous indefinite gate production.

## 5. Causal and adversarial controls

1. **Freeze the token.** Send a first input and run its three native rewrites without updating the environmental cache; the old gate is consumed. The adapter rejects the second input, demonstrating that the extra environmental retargeting is operationally required.
2. **Remove the contact.** Construct a dormant gamma or delta packet without connecting it. There is no native active pair and no register update.
3. **Invalid service name and root.** A different name fails resolution; an unwired root cannot register a service.
4. **Native scheduling and agent relabeling.** Twenty-four relabeling cases and twelve alternate scheduling cases retain the expected binary readouts. These are bounded controls, not a proof for arbitrary scheduler or adversarial environment.
5. **Independent replay.** The verifier reconstructs every host packet and contact in archived witnesses and executes every native rewrite afresh; it separately advances the external observer and checks both native and environmental event states. It rejects tampered event hashes and altered contact targets.

## 6. Scientific status and interpretation

| Claim | Result |
|---|---|
| Six original interaction-combinator rules unchanged | Yes |
| Stable string-addressed client-facing service | **Yes, as external adapter semantics** |
| Native pointer moves between physical agents | Yes, inherited from G-045 |
| Independent finite gamma/delta message history storage | Yes, inherited from G-045 |
| Native service name or boundary token exists as a mathematical agent | **No** |
| Same original physical port reused after gate consumption | **No** |
| Environment retargets without any graph/state observation | **No** |
| Host-free message manufacture and contact | **No** |
| New gates and register capacity grow independently of preconstruction | **No** |
| Autonomous native communication or digital life | **Not demonstrated** |

The distinction is non-negotiable: a stable public *name* is not a stable physical *contact*, and an external routing adapter is not a seventh native rewrite rule merely because the underlying computation uses the original six.

## 7. Next falsifiable objective — G-048

**Test endogenous message production and delivery inside a closed Genesis net**, without host packet manufacture, dynamic address resolution or host-induced contacts after initial world construction. Require a predeclared observable protocol for at least two distinct symbols and a second-generation native event that actually reaches a recipient, with causal counterfactuals differentiating internal communication from merely consuming a preprogrammed finite chain. Track all substrate/fuel resources and reject any claim of unbounded communication based solely on preallocated circuitry. If no construction succeeds, establish a bounded search result and an explicit obstruction under the examined conditions.
