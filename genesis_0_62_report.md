# Genesis scientific report — G-062

## Result
Positive finite causal receiver succession and separate persistent records; full same-type recurrent restoration remains unresolved. G-061's 700-entry manifest was verified before changes. G-062 uses only the original native rewrite kernel after initialization.

## Construction
Start with G-061's 19 agents and 21 wires. Add agents 20,21 gamma cleaners, 22 delta cleaner, 23,24 gamma gate, 25–28 gamma markers. Remove first token loop wire (5,2)--(6,2), original output (7,2)--(19,1), and direct second delivery (18,2)--(7,1). Add (5,2)--(20,0), (6,2)--(21,0), (7,2)--(22,0), (22,1)--(22,2), (20,1)--(23,0), (21,1)--(24,0), (20,2)--(25,1), (21,2)--(26,1), (23,2)--(27,1), (24,1)--(28,1), (18,2)--(24,2), (7,1)--(23,1). The 28-agent, 30-wire net has two initially enabled source pairs. Capacity 120, fuel 60. The first delta token is no longer loop-coded: its auxiliaries reach the two gamma cleaners. The second token retains the loop code. Both are born natively. This is an intentionally changed first-token interface, not a drop-in G-061 receiver.

First gamma-delta receipt births deltas p,q and gammas r,s. r,s meet cleaners 20,21; q meets cleaner 22. Each of the three annihilations can occur independently, but only their combined completion connects gate principals 23,24. The crossed gamma gate annihilation then attaches the successor p to the second token path and connects independent readiness markers 27,28. p's auxiliaries attach to markers 25,26 after the gamma cleanups; the second token's loop splices these markers together during delta-delta reception. The two marker wires are persistent in the terminal quiescent net and disjoint from one another. These are receipt/readiness records, not an implementation of full G-060 authorized data release. The successor is delta, not gamma, and is consumed by the second receipt. No reusable terminal receiver remains.

## Exhaustive audit
Enumerate every enabled pair using the original Universe.rewrite and memoize state digest plus tracked identities, reception count and early-reception flag. Sum branch multiplicities. Observer identities are not inputs to rewrite or a native identity encoding. The predicate requires correct first token at gamma receiver 7, correct second loop token at native-born p, all three cleanup interactions and gate removal before second receipt, correct p marker connections and readiness record at that moment, and both separate marker wires and quiescence at termination. Unexpected receipt interactions are rejected early. Representative trace hashes are stored and replayed independently. Counts are execution paths, not independent trials.

| Case | Strict accepted | Early terminal | Rejected | Bounded | Memo states |
|---|---:|---:|---:|---:|---:|
| Gated | 648648 | 0 | 0 | 0 | 436 |
| Bypass | 648648 | 981288 | 0 | 0 | 463 |
| 30 single-wire cuts | 0 | 0 | 7355466 | 0 | 8251 |

The bypass reconnects (18,2)--(7,1) directly instead of the two gate data connections; the gate still produces the readiness record independently. Thus its terminal records can match despite premature receipt. The gated baseline has 16 rewrites per completed path. All three cleanup pairs must disappear before the gate can activate because the gate principal wire traverses their annihilation splices. Every baseline schedule completes with both records and no early reception. Cuts are distinct initial universes, not runtime mutations. Rejection counts include early rejected branches.

## Limits and next objective
The experiment uses finite prewired sources and distinct token interfaces. It proves strict finite succession with records, not restoration of the original gamma type, shared ingress, native duplicate discrimination, repeated authorization cycles, autonomous construction, or independent intelligence. G-063 should seek a same-type gamma successor with a common token interface and native readiness gating, before testing repeated cycles. No new mathematical rule is introduced.

## Reproduce
Run `python g062_restore.py`, `python -m unittest test_g062 -v`, and `python g062_verify_package.py`. Four new tests passed, including complete experiment reproduction and archived hash replay. The kernel and all inherited files are unchanged.
