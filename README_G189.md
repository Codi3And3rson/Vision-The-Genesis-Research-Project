# Genesis 1.89 — G-189
Run from the extracted archive with Python 3 (standard library):

```
python -S g189_verify_package.py
python -S -m unittest test_g189
python -S g189_demo.py
```

The monolithic demo can exceed restrictive execution limits; replay in batches with `python -S g189_batch.py 0 100`, then 100 200, etc., through 1100 1200. Recorded aggregate replay is in `g189_batch_results.json`. `g189_demo.py --full` additionally regenerates the branch segments and all waste searches. Full experimental regeneration scripts: `g189_research.py`, `g189_synthesis.py`, `g189_waste.py` (run in a separate working copy, since these rewrite evidence files). See `genesis_1_89_report.md` for exact scope and limitations.
