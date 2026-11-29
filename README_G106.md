# Genesis 1.06 / G-106

Binary directed flow and exact mixed-normalized macro quotient. No changes to founding kernel. See `genesis_1_06_report.md`.

Reproduce from the package root with Python standard library:

```
python -m unittest -v test_g106
python g106_macro.py small
python g106_macro.py inherited
python g106_macro.py 6 600
python g106_macro.py 8 600
python g106_macro.py 10 600
python g106_macro.py 12 600
python g106_dual.py
python g106_verify.py rows
python g106_verify.py local
python g106_verify.py closures
python g106_verify_package.py
```

The three high-budget retries are preserved in `g106_retry.json` and reproduced by the unit tests. The dual replay is reproduced by the unit tests. Regeneration commands write results; run in a copy to preserve the manifest. No human execution required for the completed research. The native kernel's actual capacity and fuel remain finite implementation limits; mathematical theorems quantify across sufficient limits. No positive bounded active witness yet.
