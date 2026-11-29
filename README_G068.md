# Genesis Seed 0.68

G-068 adds a partial support-regeneration experiment without changing the original kernel or inherited files. See `genesis_0_68_report.md` for scope, positive result and limits. Two persistent loop roles regenerate; per-stage gates and collectors remain externally provisioned.

Run from this directory:

```sh
python g068_verify_package.py
python -m unittest -v test_g068 test_g067
python g068_regenerate.py
python g068_screen.py 4
```

The screen is deterministic and the baseline schedule audit is exhaustive for the finite test graphs. The 16-stage path count is a memoized exact count, not independent trials.
