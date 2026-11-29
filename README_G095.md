# G-095

Read `genesis_0_95_report.md` for the directed-cycle growth theorem, experimental results, limitations and next objective.

Run from the extracted package root with Python 3:

```
python g095_verify_package.py
python -m unittest -v test_g095
```

Saved experiments: `g095_search_{4,6,8}.json`, `g095_growth.json`, `g095_cycle_growth.json`, `g095_transport.json`, `g095_register.json`. Reproduce the search with `python g095_search.py 4 1600`, `python g095_search.py 6 2200`, `python g095_search.py 8 500`; then `python g095_growth.py`, `python g095_cycle_growth.py`, `python g095_homeostasis.py`, `python g095_register.py`. These write results in the working directory; run on a copy if preserving the manifest. The native kernel is unchanged.
