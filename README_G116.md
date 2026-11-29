# Genesis 1.16 — G-116

Read `genesis_1_16_report.md` for exact claims, results and limitations. Three recurrent structures admit a fitted radius-four policy, all 21 one-step off-period choices have short native recovery paths, and two families have closed active quotients under a simple externally imposed annihilation-first policy. None has native schedule-independent boundedness.

Verify the extracted package before adding files:

```sh
python g116_verify_package.py
```

Reproduce in a working copy using Python 3 and NetworkX (inherited modules may require NumPy/SciPy):

```sh
python g116_policy.py
python g116_envelope.py
python g116_mutation.py
python g116_priority.py
python -m unittest -v test_g116 test_g115.G115.test_kernel test_g115.G115.test_g086 test_g115.G115.test_g093
```

All evidence JSON files include native states or paths. Observer caps are not kernel changes. The founding kernel and all inherited files remain unchanged.
