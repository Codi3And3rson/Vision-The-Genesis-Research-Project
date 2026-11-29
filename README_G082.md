# G-082 completion-coupled delta topology

Partial milestone: verified exact native two-channel completion on safe schedules; all candidate topologies have unsafe alternatives. No change to founding kernel or inherited protected baseline.

Run from this directory with Python 3:
```
python g082_inverse.py direct 5 40
python g082_inverse.py carrier 5 30
python g082_ancestry.py direct 5 35
python g082_ancestry.py carrier 6 35
python g082_results.py
python -m unittest -v test_g082
python g082_verify_package.py
```
The reverse searches are beam-bounded and may take time; the archived results allow candidate-level re-audits without regenerating the beam. These commands overwrite generated result files with reproducible content. Run package verification before regeneration. See `genesis_0_82_report.md` for exact contract, findings and limitations.
