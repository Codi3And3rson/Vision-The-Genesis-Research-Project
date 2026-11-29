# Genesis Seed 1.04 — G-104
Read `genesis_1_04_report.md` for proofs, findings and limits.

Reproduce from package root:

```sh
python g104_verify_package.py
python -m unittest -v test_g104
```

`g104_defects.py` audits the local binary rules and exhaustive three-agent cases; `g104_odd.py` tests marked five-agent attachments; `g104_epsilon_polar.py` verifies bipolar epsilon cycles and connected odd initial witnesses; `g104_inherited.py` checks inherited recurrence traces. JSON files retain witnesses and counts. The original kernel is unchanged. All experiments use only native rewrites after graph initialization.
