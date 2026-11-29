# Genesis G-193 — Species-Ledger-Guided Reproductive Synthesis

## Objective and result

Integrate the G-192 count-vector lower bound into the restricted reproductive search, compare it against population-only bounds under identical search budgets, and validate a stronger inventory-aware relaxation. No kernel modification, live agent insertion or rewiring was made. No autonomous reproduction was found. The 13 parents were selected from the inherited G-192 set to cover several trajectories; no new parent family or new inverse repair programs were generated in this objective. The existing expanded banks were reused (1,987 per daughter family and the retained parent repair banks).

## Mathematical constraints

Order counts as (gamma, delta, epsilon). A native rule's change vector and minimum required inventory are respectively:

| Rule | Change | Required inventory |
|---|---|---|
| gamma-delta | (1,1,0) | (1,1,0) |
| gamma-gamma | (-2,0,0) | (2,0,0) |
| delta-delta | (0,-2,0) | (0,2,0) |
| epsilon-epsilon | (0,0,-2) | (0,0,2) |
| gamma-epsilon | (-1,0,1) | (1,0,1) |
| delta-epsilon | (0,-1,1) | (0,1,1) |

Population-only lower bound: ceil(abs(sum(x)-sum(y))/2). The unrestricted ledger computes shortest paths on count changes, ignoring availability. The inventory-aware ledger permits only changes whose input counts meet the rule's required inventory. A second Boolean state records whether any one of the four possible splitting rules (gamma-gamma, delta-delta, gamma-epsilon, delta-epsilon) is included. Reverse BFS starts at (target,false), subtracts each rule vector, checks the predecessor inventory in inventory mode, and ORs the splitting flag. This enumerates all relaxed reverse paths within the requested horizon. A connected source and disconnected endpoint require at least one splitting-capable rule (G-191); this flag is a necessary, not sufficient, condition for separation. Every native history maps to a relaxed path, so all three bounds are admissible; the inventory-aware bound is never weaker than the unrestricted ledger. Missing distances mean no relaxed path within the specified horizon, not necessarily global impossibility. The absence of any species is irreversible: new gamma/delta require both, while new epsilon requires epsilon.

Example: (2,2,0) -> (4,4,0) requires at least two interactions without the separation constraint and at least six with it. Four mixed events and two same-species annihilations attain six in the count relaxation; this is not a topology construction proof. (4,0,0) -> (2,2,0) has unrestricted ledger distance four but is inventory-impossible for any horizon, since delta is absent initially.

For a split A+B and assigned targets P,D, the sum of independent lower bounds is admissible. It bounds the joint repair cost and reserves enough budget for the second branch. A known repair with length equal to its lower bound is certified optimal. Otherwise bounded BFS searches for a shorter repair before falling back to the known certificate. A capped branch search is recorded even if it finds a path, since shorter alternatives might remain unexplored. Search remains restricted: only a connected continuing trunk after certified waste contraction, exactly two branches at productive split, independent single-target repair paths of at most six interactions total. The contract policy greedily eliminates certifiably extinct components. The result is not exhaustive for arbitrary reproductive histories.

## Matched search design and outcomes

13 inherited parents, 19 tiers per method: all 13 at (depth 10, trunk cap 100), six of those at (depth 14, trunk cap 240). Branch-state cap 48. All three methods have identical parent/target inputs, bank contents, ordering and nominal limits; stronger pruning can change which states are admitted under a cap. The ledger variants both include the obligatory splitting flag, so the comparison is a combined method comparison rather than an ablation of that flag alone. Counters below exclude the internal search for extinction certificates, inverse-bank generation and count-space BFS; they are not runtime measurements.

| Metric | Population | Ledger + split | Inventory + split |
|---|---:|---:|---:|
| Search tiers | 19 | 19 | 19 |
| Admitted topology-state incidences | 2204 | 2063 | 2007 |
| Native trunk transition trials | 8858 | 8367 | 8189 |
| Native branch transition trials | 13321 | 672 | 30 |
| Branch search queries | 324 | 100 | 4 |
| Split checks | 565 | 474 | 474 |
| Split assignment prunes | 1146 | 1508 | 1868 |
| Restricted negatives | 7 | 10 | 10 |
| Capped tiers | 12 | 9 | 9 |
| Restricted negatives, largest tier per parent | 5 | 6 | 6 |
| Capped parents, largest tier | 8 | 7 | 7 |
| Exact reproductive hits | 0 | 0 | 0 |

The inventory method reduces explicit branch transition trials by 99.77% relative to population-only and explicit trunk+branch trials by 62.94%. It closes three more tier cases negatively, corresponding to one additional parent at its largest tested tier. No sterile classification beyond the restricted model follows.

## Independent audit

Independent forward count-space BFS (sources of each count 0..3, total at most 8; horizon 5; targets include that lattice and reachable endpoints) compared 11,558 flagged/unflagged distances against reverse BFS. All agreed. In 1,671 comparisons inventory was stronger than unrestricted ledger; in 11,026 unrestricted ledger (including splitting flag when requested) was stronger than population-only. Counts include horizon-impossible cases represented by an infinity sentinel. All 1,824 G-192 repair certificates (4,832 native steps) replayed with every prefix admitted by the inventory lower bound. Four prepared G-192 split constructors were recovered under all three methods, 12 traces total, 96 native interactions. The exact final state including fuel was replayed for each; they reconstruct two recurrent daughters, not the original prepared parent. 12 targeted G-193/G-192 tests passed. The final matched experiment was regenerated with byte-identical evidence after corrections.

## Limitations and research decisions

During development the first audit found a fuel-counter reset across search states; subsequent searches preserve actual fuel. A cap-accounting correction records a potentially nonoptimal branch result after omitted states. The final rerun produced byte-identical evidence to the corrected pre-cap-change run. The full historical regression was not run. The methods are host-side analysis and do not change the native universe. Selection, budgets, flag design and bank reuse were investigator decisions. No fresh inverse repair programs or new parent families were explored in this phase; targeted inverse synthesis remains outstanding. Independent mathematical review remains outstanding. No user intervention is required for these computational tests.

## Next objective — G-194

Inventory-guided inverse frontiers and new parent architectures. Use the admissible bounds to prioritize inverse repairs that intersect actual reachable split-frontier signatures; test fundamentally distinct parent families rather than extending only the existing six-agent trajectories. Compare matched budgets, retain exact native certificates, and distinguish finite constructor capacity from parent-restoring production of an independently nonvanishing descendant. Seek P ->* P + D and consecutive viable emissions, without live insertion or rewiring.
