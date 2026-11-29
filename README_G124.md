# Genesis 1.24 — G-124

Annihilation Return-Path Obstruction and Native Realizability. See `genesis_1_24_report.md` for full structural proofs, polarity-resolved routing, finite controls, restricted marked-wire searches and limitations.

Verify a clean extraction: `python g124_verify_package.py`.

Reproduce in a separate working copy with Python 3 and NetworkX (plus inherited dependencies). The G-124 experiments use the unchanged native kernel and do not require new SMT queries.

```sh
python g124_local.py
python g124_routes.py
python g124_closure.py
python -m unittest -v test_g124 test_g123.G123.test_transport_cycle test_g115.G115.test_g086 test_g115.G115.test_g093
```

The experiment logs `g124_local.json`, `g124_routes.json`, and `g124_closure.json` are deterministic outputs. The test log includes experiment progress; wall-clock durations may vary. Regenerating evidence in a working copy is separate from verifying the immutable released manifest. No universal bounded native recurrent witness has emerged. External peer review remains outstanding.
