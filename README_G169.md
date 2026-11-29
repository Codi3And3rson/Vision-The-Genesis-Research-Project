# Genesis 1.69 — G-169

Extract the complete cumulative ZIP into a new directory. From that directory run:

```
python -S g169_verify_package.py
python -S g169_demo.py
python -S -m unittest test_g169 test_g168 test_g167 test_g166 test_g165 test_g164 test_g163 test_g162 test_g161
```

The G-169 demo regenerates all new evidence using the Python standard library. It may take longer than a simple stored-result replay. To regenerate individual evidence files, use g169_ideal.py, g169_audit.py and g169_positive.py and g169_wavecheck.py in a separate working copy; the manifest will no longer match if evidence changes. Read genesis_1_69_report.md for proof assumptions, exact finite closure, and limitations. No exact reproductive constructor has been demonstrated. The founding kernel is unchanged.
