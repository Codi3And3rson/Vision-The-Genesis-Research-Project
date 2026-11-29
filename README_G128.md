# Genesis 1.28 — G-128

Multi-Entry Slack Synthesis and Compensation-Cover Balancing. See `genesis_1_28_report.md` for proof, scope and limitations.

Verify clean extraction: `python g128_verify_package.py`.

Reproduce in a separate working copy with Python 3, NetworkX, libz3 and inherited dependencies:

```sh
python g128_search.py
python g128_full.py
python g128_ledger.py
python g128_balance.py
python g128_coupling.py
python -m unittest -v test_g128
```

The full native sweeps test 564 distinct generated specs, including all 516 generated full-cover specs. All returned UNSAT. Eight pinned disjoint controls are SAT. The exact slack ledger is a conditional theorem for arbitrary exact binary periods; abstract compensation allocations are not native realizations. No intrinsically bounded recurrent organization was discovered. Kernel unchanged.
