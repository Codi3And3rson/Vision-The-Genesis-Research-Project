# Genesis Seed 2.00 — G-200
Extract the archive to a new directory and run Python 3.10+ from that directory.

```
python -S g200_verify_package.py
python -S g200_demo.py
python -S -m unittest test_g200 test_g199
```

To regenerate the evidence in a separate working copy (overwrites evidence files):

```
python -S g200_research.py redesign
python -S -c "from g200_research import *; open('g200_audit.json','w').write(json.dumps(audit_screen(read('g200_redesign.json')),separators=(',',':'))+'\n')"
python -S g200_research.py control
python -S g200_research.py recovery
python -S g200_followup.py new
python -S g200_followup.py refine
python -S g200_masks.py
python -S g200_mask_audit.py
python -S g200_lineage.py
```

Separate runs avoid combined execution limits. The expanded prefix search is intentionally retained as a capped comparison; the full-mask audit resolves it. Standard library only for new code. See genesis_2_00_report.md for scope, results, proof assumptions, limitations and next objective. The founding kernel is unchanged.
