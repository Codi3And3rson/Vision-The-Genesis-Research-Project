# Genesis 1.78 — G-178
Extract to a new directory. Standard-library checks:

```
python -S g178_verify_package.py
python -S g178_demo.py
python -S -m unittest test_g178 test_g177 test_g176 test_g175
```

Optional full bounded search regeneration: `python -S g178_demo.py --full`. To regenerate original search evidence in a working copy: `python -S g178_fixed.py` then `python -S g178_targeted.py`. All experiment results are local closed binary experiments; read genesis_1_78_report.md for limits. Founding kernel unchanged. Reproduction unresolved.
