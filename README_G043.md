# Genesis Seed 0.43 — Fixed Two-Contact Interface and Native Splice Boundary

**Outcome: one-shot native topology writing, but no fixed-port renewable two-symbol communication.** G-043 extends G-042's single-wire boundary experiment to a predeclared **two-wire physical interface**. All kernel rewrite rules and inherited sources are unmodified.

In an exhaustive fixed packet family, 2,784 two-symbol designs were checked (928 in each of three configurations). Valid two-symbol designs numbered 900 per configuration. Two auxiliary dock geometries produced 36 native boundary-splice trials each, but no reusable dock with persistent seed memory. Mixed auxiliary/principal contacts consumed the original principal gate in all 1,800 valid single-symbol trials. A connected internal active clock did not respond differently to gamma versus delta than to the sham condition. An additional **32-contact fixed two-auxiliary gamma control** rewrote natively on every contact, released both ports each time, and stored no intrinsic seed memory.

**Important caution:** Direct host attachment of a gamma/delta agent can alter a root-port token without any native computation. All auxiliary-only rewrites in this family were activated inside the packet **before contact**. The study differentiates those from causal native changes and makes no claim of autonomous communication.

## Run from the ZIP

```bash
python -m unittest -q test_g043
python g043_verify_package.py
python g043_verify_package.py --full
python g042_verify_package.py
python g043_service.py
```

The full **980/980** regression suite passed (330 early, 143 middle, 507 recent including 47 new G-043 tests). The full inherited test commands remain available in earlier readmes. The early SQLite group emitted nonfatal connection-resource warnings.

## New files

- `g043_service.py`: three fixed two-contact geometries, exact bounded survey, splice witnesses, connected active-clock and packet-only controls.
- `g043_service_results.json`: summary counts, all selected trace histories, causal controls, and reproducible trial geometry.
- `test_g043.py`: focused G-043 tests.
- `g043_verify_package.py`: SHA-256 manifest checks, founding source integrity, and independent kernel-event replay; `--full` recomputes the bounded study.
- `genesis_0_43_report.md`: exact scope, proofs, results, negative controls, and G-044 direction.
- `G043_FILE_MANIFEST.json`: pinned hashes for all package files other than itself.

**Scientific limits:** fixed physical ports are not interchangeable with a dynamically named logical service; external host supplies both edges; no full binary renewable decoder was demonstrated. Other interaction-net constructions are not ruled out by this bounded survey.
