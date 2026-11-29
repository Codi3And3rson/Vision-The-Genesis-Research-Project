# Genesis Seed 0.97

G-097 classifies 3,075 distinct sampled alternative architectures: 2,193 normalizing, 882 growth-certified. No bounded active recurrence was found. The founding kernel is unchanged.

Read `genesis_0_97_report.md` for the proof, scope and limitations. Reproduce tests with `python -m unittest -v test_g097` and verify files with `python g097_verify_package.py`. All scripts use the standard library.

Completed first-pass searches: `python g097_synthesis.py 5 700` (also 6, 8, 10 with 700; 12 with 100; 16 with 50), `python g097_synthesis.py mutate 350`. Then run `g097_refine.py`, `g097_subnets.py`, `g097_deep.py`, `g097_recurrence.py`, `g097_remaining.py`, `g097_last.py`, `g097_validation.py` in order. Full searches can be expensive. Saved JSON files contain initial graphs, native witness sequences and outcomes. The unit tests re-generate all candidates and replay saved witnesses rather than repeating the entire search. The final search is complete only for the sampled family; no universal impossibility theorem is claimed.
