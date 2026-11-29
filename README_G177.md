# Genesis 1.77 — G-177
Extract the cumulative archive to a new directory. Standard-library verification:

```
python -S g177_verify_package.py
python -S g177_demo.py --full
python -S -m unittest test_g177 test_g176 test_g175
```

The default demonstration replays native certificates and regenerates endpoint and short audit results; --full also regenerates all 48 primary policy results. Optional evidence regeneration in a working copy: `python -S g177_research.py` and `python -S g177_demo.py --audit`. Read genesis_1_77_report.md for scope and limitations. Reproduction unresolved; kernel unchanged.
