# Genesis Seed 1.36 (G-136)

Cumulative checkpoint, original kernel unchanged. Verify before regenerating evidence:

```
python g136_verify_package.py
python -m unittest test_g136 test_g135 test_g134
```

Regenerate G-136 evidence (existing research dependencies NumPy, SciPy, NetworkX and inherited tools required):

```
python g136_cores.py
python g136_interfaces.py
python g136_product.py
```

- `genesis_1_36_report.md`: proofs, experimental methods, limitations and next objective.
- `g136_cores.json`: exact native projected cores, min/max certificates, minimum states and sequences.
- `g136_interfaces.json`: 120 prepared gate-release cases and four binary selector designs; delayed gate and continuation evidence.
- `g136_product.json`: 15 exact independent-product attainment sequences.
- `g136_tests.txt`: regression results.

The selector and fission gates are externally prepared once. Only the native kernel executes thereafter. They demonstrate release and one-use structural selection, not autonomous reproduction. The 12-agent minimum and 52-agent ceiling are exact within one recurrent core class, not global minima. The gate-root ceilings are conservative.
