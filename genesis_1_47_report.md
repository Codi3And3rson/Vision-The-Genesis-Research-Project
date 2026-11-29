# Genesis 1.47 — G-147: Recurrent Coupled Signal Modules and Reusable-Interface Closure

## Scope and result

G-146's prepared communication modules exhaust a finite inventory. G-147 replaces that approach with a recurrent coupled topology: a two-sheet graph cover of an existing bounded core. This is a new native construction of enduring structural information, not yet a reusable parent-to-recipient communication transducer. No change to the founding kernel, no new agent type, no graph changes after initialization. Mathematical statements concern the resource-unrestricted kernel (finite host capacity and fuel remain practical limits).

Five base cores are taken exactly from `g136_cores.json`. A base wire connects indexed ports `(a,p)` and `(b,q)`. Its two-sheet lift connects `(a,s,p)` to `(b,s xor v_e,q)` for each `s` in {0,1}. Here the sheet labels and the binary voltage are observer coordinates only; the native kernel sees ordinary gamma/delta agents and ordinary wires. For a connected base, a cover is connected iff some closed walk has odd voltage. Changing local sheet labels by g_a adds g_a xor g_b to each edge; fixing spanning-tree voltages to zero is a unique representative of this relative gauge class. In particular, zero gauge class denotes a disjoint double copy. The gauge class is relative to the supplied base projection, not a canonical invariant of the unlabeled native graph.

## Linear period transport

Execute the two lifts of every reference event before proceeding to the next base event. The two redexes are disjoint. For an active pair with principal voltage t, label both lifted reactions by the sheet of the first agent (gamma for mixed). The other agent participates with sheet s xor t. In a mixed reaction all newborns in that reaction carry its local sheet label; internal newborn K2,2 wires have zero voltage. Replacement of the second parent's auxiliary ports by newborn principals contributes t, and replacement of the first parent's contributes zero. For an annihilation each splice joining the two consumed agents' auxiliary endpoints contributes t. The voltage of any resultant wire is the XOR of the segments of its boundary path. Closed internal paths disappear under the kernel's gluing operation. The base wire set after each paired reaction is reproduced exactly. These operations are linear in the input voltages, as is spanning-tree normalization. A change of input gauge can change the local labels assigned to the lifted events but not the output relative gauge class.

Thus the base period and its fixed boundary correspondence induce a linear map T on the gauge-reduced cycle space. `g147_cover.py` measures the matrix by native basis lifts and verifies 32 additional random vectors per base. `g147_strands.py` independently propagates formal GF(2) bitmasks through boundary paths (only using the kernel for the base geometry) and reproduces every column. It also verifies the null effect of each single-agent gauge change. Since the images of powers of T form a descending chain, once the rank stabilizes T is an automorphism of the stable image. Exactly the elements of that image are periodic, with the zero vector the disconnected control. Each nonzero orbit returns to its initial cover by local sheet relabeling and the base boundary mapping. This is an exact recurrence of indexed-port topology, not a claim of temporal determinism.

| Base | Cycle dimension | Image ranks | Nonzero stable vectors | Nonzero orbits | Orbit lengths represented |
|---|---:|---|---:|---:|---|
| Original | 8 | 8,8 | 255 | 79 | 1,2,3,6 |
| 72 | 15 | 15,8,8 | 255 | 127 | 1,3 |
| 264 | 13 | 13,8,7,6,6 | 63 | 39 | 1,2 |
| 278 | 16 | 16,8,8 | 255 | 143 | 1,2 |
| 371 | 16 | 16,8,8 | 255 | 127 | 1,3 |

Exhaustive enumeration of the stable vectors: 1,088 including five zero controls, 1,083 nonzero, 515 nonzero relative orbits. All 1,088 underwent a native paired sweep, 67,584 interactions; all output gauge classes agreed with T, and both endpoints of each sweep had the expected component count. This is not an enumeration of every asynchronous native state. 320 sampled initial gauge vectors were additionally classified by the algebraic transient length, including the noninvertible cases.

## Population theorem (two-sheet covers)

For the certified finite-lifetime base periods, use their inherited exact causal event and reconvergence theorem. The paired unfolding of the lift provides two instances of every base event occurrence. Each base causal dependency is a principal-strand provenance dependency. Select one corresponding occurrence/path of the source event for each base lag edge. In the paired unfolding the lifted strand traverses the same base path, with the sheet uniquely transported by a sequence of bijections. Consequently, for a dependency from base phase a at occurrence k-d to base phase b at occurrence k, k>=d, the two lifted b events depend on the two distinct lifted a events at that occurrence (possibly permuted). This holds even when voltage changes between periods. The dependency supplies an injection from the executed b events with k>=d into executed a events. The first d occurrences contribute at most 2d further events. Thus for total executed counts C_i over the two fibers of each base phase,

    C_b - C_a <= 2d.

This argument is not restricted to prefix-ordered occurrences. The paired reference unfolding is fair/cofinal: all base events recur, and all lifted agents have finite lifetimes under it. The inherited disjoint-active-pair commutation and event-identity theorem ensures any finite native prefix is an ideal of this unfolding; an enabled event outside the unfolding would persist until consumed and contradict finite lifetimes. Therefore the inequality applies to unrestricted finite native executions. With weights w_i in {+2,-2}, the exact population is 2N_base + sum_i w_i C_i. Multiply the base integral shortest-path matching/flow inequality by two, obtaining N_lift <= 2U_base, and apply the reversed weights for N_lift >= 2L_base. The bounds are attainable: lift both copies of every event of a finite base extremum-attainment execution, in its prescribed order. The two lifted redexes commute and project to the next base graph. Thus every such two-sheet cover (including nonrecurrent transient voltage patterns) has the exact scaled extrema, conditional on the inherited base causal certificates. This theorem also suggests finite higher-degree covers, but they were not tested here. Finite host budgets are excluded from the mathematical claim.

A separate computation on the twelve explicit recurrent lifted witnesses reconstructs the actual full lifted phase graph using `fixed_transducer` and checks strong connectivity, maximum ideal G=0, both independent shortest-path assignment certificates, and native attainment of both extrema. This is an independent check of the scaled bounds, rather than using the scaling theorem as a substitute for native replay. The exact minimum is a reachable state, not necessarily the chosen synchronous cover boundary. All initial agents have been consumed within 35–96 interactions in independent asynchronous trials and reconvergence restores the exact event-labelled boundary. Random trials also checked connectedness for the first 512 steps of each representative, but arbitrary-order connectedness at every intermediate state is not claimed from this sample.

| Base | Sampled voltage orbit lengths | Native period range | Initial population | Exact min/max |
|---|---|---|---:|---|
| Original | 1,2,3,6 | 32–192 | 28 | 28/152 |
| 72 | 1,3 | 64–192 | 56 | 28/160 |
| 264 | 1,2 | 32–64 | 48 | 24/104 |
| 278 | 1,2 | 96–192 | 60 | 28/148 |
| 371 | 1,3 | 64–192 | 60 | 28/160 |

The primary reproducible example is the period-two connection orbit of reduced core 264. Gauge-fixed vectors encoded in the sorted base-wire bit order are 12800 -> 3159040 -> 12800. These are external coordinates, not native message values. Its reference period contains 64 native rewrites; chosen root has 48 agents, reference peak 52, exact reachable minimum 24 and maximum 104. `g147_demo.py` validates the matching inequalities and both native attainment traces and executes 64 reference periods and 4096 additional random interactions, with observed range 30–72 and complete initial-agent turnover at interaction 57.

## Evidence and limitations

- 189 native basis evaluations and 160 random linearity/gauge checks; 189 independently reconstructed matrix columns, 5,868 symbolic strand-wire comparisons and 126 single-agent gauge checks.
- 67,584 native interactions across 1,088 stable-vector sweeps; 320 transient classifications are algebraic samples, not native exhaustive transient replays.
- 40,960 reference rewrites across 12 representative certificates; 6,316 lifted causal edges, 24 exact extrema attained in 2,392 native interactions.
- 6,144 representative random interactions with 68,692 enabled-event checks; another 12,288 random interactions with 1,509,376 aggregate causal inequality checks and 1,024 completion interactions; all twelve reconverged exactly. Additional standard-library demo 4,096 random interactions.
- The choice of double covers, spanning trees, base periods, representative per orbit length, and random seeds is a research decision. All five base cores were tested. The first twelve representatives all have a single causal SCC; the other stable vectors have exact boundary recurrence and the scaled bound theorem but no separately constructed full lifted causal graph. Nonzero relative gauge classes and orbit lengths do not establish distinct unlabeled native identities or minimal periods. The count of cross-sheet events depends on sheet labeling and is not a physical communication rate. No separately functioning parent and recipient, autonomous readout, persistent independently identifiable relay role, transmission of an identity-invariant parental signal, self-reproduction or inheritance is established. Mathematical review remains outstanding.

## Next objective G-148 — Native readout of recurrent coupling and role separation

Develop observable coupling signatures independent of sheet gauge and scheduling phase; seek native readout of those signatures while retaining a bounded recurrent carrier. Investigate permutation covers with more than two sheets and characterize role separation between a continuing carrier and resource. Require repeatable readout with explicit state restoration rather than counting new disposable modules. Establish native tests and exact bounds before claiming communication or inheritance.
