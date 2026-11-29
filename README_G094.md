# G-094 — Closed resource recycling and renewable work interfaces

Read `genesis_0_94_report.md` for scope, exact construction and limitations.

Reproduce from this directory using Python 3:

```
python g094_recycling.py 6
python g094_recycling.py 8 3000
python g094_recycling.py 10 6000
python g094_recycling.py 12 4000
python g094_graph.py
python g094_general.py
python g094_register.py
python g094_experiment.py
python -m unittest -v test_g094
python g094_verify_package.py
```

Reproduction regenerates deterministic experiment files. Run package verifier before regenerating results if checking distribution integrity. `g094_open_audits.json` records the three cap-16 graph audits reproduced by the tests. Prior G093 feedback remains verified; G094 recurrence is a separate experimental construction, not a replacement.
