# Genesis Seed 2.01 — G-201

Extract to a new directory. Use Python 3.10+ from that directory.

```
python -S g201_verify_package.py
python -S g201_demo.py
python -S -m unittest test_g201 test_g200
```

To regenerate the new evidence in a separate working copy:

```
python -S g201_research.py
python -S g201_audit.py
python -S g201_capacity.py
```

The new code uses only the Python standard library and inherited Genesis modules. The graph records exact connected topology equivalence, not similarity. The connector search is bounded to connected prefixes; its capped results are unresolved. See genesis_2_01_report.md for method, evidence, limitations and next objective. No live insertion or rewiring is performed. The founding kernel remains unchanged.
