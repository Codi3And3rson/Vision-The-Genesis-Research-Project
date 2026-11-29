# Genesis 1.72 — G-172
Extract the cumulative archive into a clean directory. Standard-library only:

```
python -S g172_verify_package.py
python -S g172_demo.py
python -S -m unittest test_g172 test_g171 test_g170
```

For complete regeneration, use a working copy and run `python -S g172_demo.py --full` (regenerates the signature, abstract-closure, audit and extended search JSON files). The default demonstration rechecks all original signature minima, native witness traces, selected parent prefixes, and summarizes saved symbolic searches. The kernel is unchanged. See `genesis_1_72_report.md` for scope and limitations.
