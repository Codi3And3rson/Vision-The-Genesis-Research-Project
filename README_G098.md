# Genesis Seed 0.98 — G-098

Original kernel unchanged. New structural color-preserving reduction theorem and constructive barrier synthesis. All 204 inherited recurrent records have two separate unbounded growth certificates, one preserving each binary color. All 1,796 new distinct barrier-directed candidates classified: 1,403 normalizing and 393 growth-certified. No universally bounded persistent system established.

Run from this directory with Python 3 (standard library):

```sh
python g098_verify_package.py
python -m unittest -v test_g098
```

To regenerate the new experiments (writes their corresponding JSON files; archive hash verification should be performed first):

```sh
python g098_experiment.py inherited
python g098_experiment.py 6 300
python g098_experiment.py 8 300
python g098_experiment.py 10 300
python g098_refine.py
python -c "from g098_refine import refine_last; refine_last()"
python g098_validation.py
```

Read `genesis_0_98_report.md` for proof, results and scope. `g098_inherited.json`, `g098_barrier_*.json`, `g098_refined.json`, `g098_last.json` contain explicit native witnesses. No runtime graph editing or new laws. G-099 investigates mutually forced color-loss barriers.
