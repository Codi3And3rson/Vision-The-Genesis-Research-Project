# Genesis Seed 1.00 — G-100

Causally linked balanced renewal bursts. 32,432 distinct layouts; 2,440 strict local handoffs; no second protected burst; 1,880 growth certificates and 560 terminating strict candidates. Original kernel unchanged. See `genesis_1_00_report.md` for exact construction, assumptions, and results.

Run from this directory using Python 3:

```
python g100_verify_package.py
python g100_linked.py 3 0
python g100_linked.py 4 0
python g100_linked.py 5 0
python g100_linked.py 6 0
python g100_linked.py 8 1200
python g100_linked.py 10 1200
python g100_delayed.py
python g100_follow.py
python g100_validate.py layouts
python g100_validate.py follow
python -m unittest -v test_g100
```

The reproduction commands write result JSON files; run in a copy if retaining the original manifest exactly. All native evolution occurs through the founding kernel. G-101: target-directed longer balanced period synthesis.
