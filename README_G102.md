# Genesis Seed 1.02 — G-102

Read `genesis_1_02_report.md` for the complete theorem, experiment and limitations.

Run from the extracted archive root with Python 3:

```sh
python g102_verify_package.py
python -m unittest -v test_g102
```

The nine tests were executed in two successful batches (see `g102_tests.txt`). To repeat the main experiments:

```sh
python g102_screen.py new 0 6
python g102_screen.py new 6 12
python g102_screen.py new 12 24
python g102_screen.py new 24 36
python g102_screen.py new 36 44
python g102_screen.py new 44 48
python g102_controls.py controls
python g102_controls.py hidden
python g102_reverse_witness.py
python g102_transport.py
python g102_validate.py witnesses
python g102_validate.py transport
python g102_validate.py diamonds
```

The merged `g102_results.json` has one record for each new target (0–47). The saved `g102_new_36_48.json` is a partial batch ending at 43; use the separately saved 44–48 batch for the rest. Preserve the saved restricted walks for index 38 (`g102_refine38_gamma.json`, `g102_refine38_delta.json`) and reproduce its final certificate using `python g102_refine.py gamma 9 300`. All search bounds are experimental observer limits. No returned growth-screened recurrence was established. The original native kernel and every inherited file are byte-identical to their manifest entries.
