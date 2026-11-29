# Genesis 1.29 — G-129

Sign-Resolved Slack and Defect-Lineage Synthesis. See `genesis_1_29_report.md` for exact mathematical derivations, experimental scope and limitations.

Verify clean extraction: `python g129_verify_package.py`.

Reproduce in a separate working copy with Python 3, NetworkX, libz3 and inherited dependencies:

```sh
python g129_lineage.py
python g129_local.py
python g129_abstract.py
python g129_synthesis.py
python -m unittest -v test_g129
```

The abstract paired-open enumeration is exhaustive for labelled slots and their signed birth-to-sink bijections, not native graphs. Native sweep: 44 distinct lifetime specs, three slack classes per spec, 132 UNSAT queries, eight pinned SAT controls. No intrinsic bounded renewal discovered. Kernel unchanged.
