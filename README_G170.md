# Genesis 1.70 — G-170

Extract the cumulative ZIP into a new directory. From that directory run:

```
python -S g170_verify_package.py
python -S g170_demo.py
python -S -m unittest test_g170 test_g169 test_g168 test_g167 test_g166 test_g165 test_g164 test_g163 test_g162 test_g161
```

The default demo regenerates the oracle and pruning audits, replays 48 selected alternative first-separation certificates, and checks stored search accounting. To regenerate the actual bounded/closed search results as well, run `python -S g170_demo.py --full` (slower). The individual generators are g170_frontier.py, g170_dynamic.py, g170_retained.py, g170_audit.py, g170_pruning.py and g170_alternative.py; use them in a separate working copy. All new code uses only the Python standard library. Read genesis_1_70_report.md for proof assumptions, finite closure and limitations. Exact productive restoration remains unresolved. Founding kernel unchanged.
