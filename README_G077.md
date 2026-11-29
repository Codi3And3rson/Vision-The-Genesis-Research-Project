# G-077 — Independent boundary-module synthesis

Result: no universally safe three-packet module for the exact isolated two-loop/active-receiver contract; five-packet positive control verified. Read genesis_0_77_report.md for scope and conditional lower bound. G-074 remains the working integrated boundary-preserving baseline.

Reproduce: `python g077_synthesis.py` then `python -m unittest test_g077 test_g076 -v`.

Evidence: g077_search.json (fixed-input family), g077_tree.json (independent family), g077_results.json (mixed witness, calibration, cuts, integrated baseline), g077_tests.txt. Use `python g077_verify_package.py` on the unmodified archive before rerunning experiments. Kernel unchanged.
