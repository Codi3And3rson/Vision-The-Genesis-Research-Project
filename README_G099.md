# Genesis Seed 0.99 — G-099

Original kernel unchanged. 24,099 distinct layouts, 4,555 full negative certificates (2,603 terminating; 1,952 growth-certified), 19,544 local-contract rejects without global classification. 764 local balanced handoffs, 352 all-order protected prefixes, zero exact returns or bounded recurrence. See `genesis_0_99_report.md` for proofs, scope and exact wiring.

Verify first from extracted archive root:

```sh
python g099_verify_package.py
python -m unittest -v test_g099
```

Reproduce experiments (rewrites corresponding results files; run archive verification before regeneration):

```sh
python g099_mutual.py cleanup 4 0
python g099_mutual.py cleanup 6 400
python g099_mutual.py cleanup 8 400
python g099_mutual.py cleanup 10 400
python g099_mutual.py dual 6 0
python g099_mutual.py dual 8 400
python g099_mutual.py dual 10 400
python g099_refine.py
python g099_burst.py 4 0
python g099_burst.py 6 800
python g099_burst.py 8 800
python g099_burst.py 10 800
python g099_exhaustive.py
python g099_prefix.py
python g099_validate.py layouts
python g099_validate.py witnesses
python g099_validate.py prefix
```

G-100: causally linked balanced renewal bursts. Do not infer a universal impossibility result from this bounded family.
