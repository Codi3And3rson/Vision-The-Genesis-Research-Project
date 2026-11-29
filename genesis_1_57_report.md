# Genesis 1.57 — G-157: Inverse Daughter-Port Synthesis and Annihilation-Pair Closure

## Objective and result

Seek a connected P with a native finite trace P ->* P disjoint-union D, where D is independently renewing. Work backward from reduced-264's exact 12-agent indexed-port target (8 gamma, 4 delta, certified recurrent range 12–52). No productive returning emitter was found. The results are necessary constraints, finite inverse-assembly controls, and negative synthesis evidence, not a reproduction proof.

## Marked-port pairing theorem

Use the all-born lifetime model of G-156. At a mixed birth, each surviving daughter's auxiliary wire connects to an opposite-species sibling's auxiliary port. If the sibling is omitted from the final daughter, that port is marked with its corresponding surviving daughter port. While the survivor lives, the wire cannot change unless its opposite endpoint is consumed. If the omitted sibling is annihilated with another marked sibling of the same species, gamma annihilation splices reversed auxiliary indices and delta annihilation splices corresponding indices. When both sides of a splice are marked, the splice permanently joins those surviving daughter ports, so their pairing must already be an edge of the final indexed-port daughter graph. Thus two marked siblings are incompatible annihilation partners whenever a doubly marked splice disagrees with that graph.

For species s, let f_s be the number of distinct mandatory annihilation siblings and nu_s the maximum cardinality matching of the compatibility graph. At most nu_s pairs of marked siblings can share one annihilation. The remaining marked siblings require separate annihilations. Necessarily A_s >= f_s - nu_s. This is a relaxed necessary condition: unmarked partners may not exist or be available; principal activation is not implied.

If an omitted sibling instead undergoes mixed creation, every attached surviving auxiliary is trapped to a newborn principal. Its target daughter agent must appear at the matching newborn index within the same target birth group. The target group must be later than the source group. Two omitted siblings cannot occupy the same species input of one target mixed event; the directed birth dependencies must be acyclic. The inverse checker enumerates the optional mixed-versus-annihilation choices and applies the matching bound. It does not claim sufficiency.

## Enumeration

At fixed M with a returning binary-only parent, g=M-2A_gamma and d=M-2A_delta. For reduced-264, M=12 gives A_gamma=2, A_delta=4 and 18 events. The prior partition filter uses all labeled nonempty birth-group injections that respect co-surviving native birth edges, partitions the daughter agents exactly, and limits birth-group count and forced annihilation slots. The new filter further restricts the omitted siblings by their exact target birth group and slot, compatibility, unique mixed inputs and acyclicity. Enumeration order is deterministic; counts are labeled partition incidences, not unique unlabelled graphs.

| Target | M | Prior-admissible | Checked | Mandatory-slot rejects | Pair rejects | Mixed assignment rejects | Admitted |
|---|---:|---:|---:|---:|---:|---:|---:|
| Original | 14 | 417264 | 200000 | 43680 | 156320 | 0 | 0 |
| 264 | 12 | 106816 | 106816 | 62608 | 44173 | 0 | 35 |
| 264 | 14 | 2030032 | 30000 | 21112 | 8776 | 26 | 86 |

Only the reduced-264 M=12 prior-admissible enumeration is exhaustive. A separately generated set of native birth-group injections, explicit mixed choice enumeration, Kahn dependency elimination and recursive partner-cover feasibility reproduced 106816 and 35 exactly. The independent implementation used 6854 cached pairing subproblems.

## Directed skeletons

For admitted partitions, allocate compatible marked sibling annihilation pairs, fill remaining slots with unconstrained birth slots, assign optional mixed inputs, and topologically schedule the required same-cycle dependencies. The remaining consumption slots can wrap around the reference cycle according to G-156's FIFO lifetime model. This is not exhaustive over pairings, schedules, or residence times. In the first batch 1000 candidates per M=12,14 were drawn from the first ten admitted partitions (seed 157031). In the second batch, 50 per every retained partition (seed 157091): 1750 at M=12 and 4300 at M=14. All 8050 were rejected by the partial-strand solver; 8049 principal contradictions and one daughter-wire contradiction. Independent endpoint-chasing rechecked each rejection, allowing the two equivalent daughter/cross contradiction categories when appropriate. Total strand steps 56624. These are symbolic proposed event sequences, not native executions. A separate regression exercises 121 further proposals.

## Older-agent inheritance lower bound

Relax the all-born assumption: some final daughter agents can be older agents from the initial P. A partition of the daughter vertex set can now mark a vertex as older at cost one instead of assigning it to a birth quartet. Dynamic programming minimizes the number of older vertices while enforcing the previous G-156 birth-group and forced-annihilation-slot capacities at each fixed M. This intentionally omits stronger partner, mixed-target, and parent-restoration constraints. Thus a lower bound, not an achievable minimum. Net species balance still holds regardless of individual age because the returning parent's population is restored.

| Target | M : events : minimum older (relaxed) |
|---|---|
| Original | 8:9:10; 10:13:5; 12:17:1; 14:21:0 |
| 72 | 8:9:10; 10:13:5; 12:17:1; 14:21:0 |
| 264 | 8:10:5; 10:14:1; 12:18:0 |
| 278 | 10:13:4; 12:17:1; 14:21:0 |
| 371 | 8:9:12; 10:13:7; 12:17:3; 14:21:0 |

## Constructive inverse controls

Starting from the exact reduced-264 target, replace selected same-species pairs by the inherited native four-agent precursor. Each module emits two functional newborns by one mixed event and two helper annihilations; unexpanded agents keep their indexed-port identities. Test all 64 subsets of one fixed six-pair partition and 96 seeded random partial pairings (seed 157077). Some controls repeat equivalent geometry, including 15 zero-module controls. All 160 finish with the exact desired graph and the stated older survivors. The initial population is 12+2m, construction length 3m, older count 12-2m; the conservative bound 52+4m follows from the inherited precursor projection. Each witness is independently replayed and then continued for 64 random native interactions within the inherited 12–52 bound. Aggregate: 1425 construction steps, 1585 projection comparisons, 10240 continuation steps. Zero-old case: 24 initial agents, 18 interactions, 12 final newborns, peak 32 in the demo, root bound 76. This finite construction *consumes* its precursor and does not return a parent; its event ledger differs from a returning emitter. It proves that the target ports are synthesizable, not that the construction is reproductive.

## Native audit

Replayed 60 inherited construction traces (15 construction and 45 reordered trials), 7812 native interactions and 120 all-born output components. There were 1595 marked sibling annihilation slots, 954 sibling mixed consumptions, 273 annihilations containing two marked siblings within the same final component, and 321 doubly marked native splices. All direct pairings agreed with the final indexed-port topology.

## Verification and limitations

195 inherited regression tests (test_g134 through test_g156) and 6 new tests passed. Inherited nonfatal file-reader warnings remain. The full minimal partition enumeration is exact within the stated prior-admissible all-born group model; the larger and original-core sweeps are deterministic prefixes, not exhaustive. Only a subset of possible lifetime allocations was tested. Older-agent bounds omit global constraints. Finite precursors were externally prepared and their construction-stage event orders selected among legal module operations; continuation used unfiltered random choices. The founding kernel was not modified. No productive emitter or autonomous inheritance was demonstrated. External mathematical review is outstanding.

## Next objective — G-158

Donor-assisted returning-constructor synthesis and inverse principal-strand closure. Use older-agent retention explicitly in the event skeleton rather than requiring every daughter agent to be newly born; constrain exact parent restoration, invert required principal activation strands, and test donor/returning-parent alternatives against native executions. Keep all previous bounds and distinguish finite precursor completion from productive self-embedding.
