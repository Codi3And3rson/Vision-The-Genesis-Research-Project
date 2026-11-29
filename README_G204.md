# Genesis G-204 — Motif Interface Extraction and Causal Module Functionality

Run from the extracted package root with Python 3.10+ (standard library for G-204):

```powershell
python -S g204_verify_package.py
python -S g204_demo.py
python -S -m unittest test_g204 test_g203
```

To regenerate the evidence and replay it independently:

```powershell
python -S g204_research.py
python -S g204_audit.py
```

The evidence files are `g204_evidence.json` and `g204_audit.json`. The research report is `genesis_2_04_report.md`. The demo is a read-only summary; the research and audit commands regenerate their respective files. The tests also replay inherited G-203 audits, which can produce harmless inherited file-close warnings. Preserve the original ZIP as a reference.

Scope: extraction is host-prepared before execution, and original-graph reference runs select only internal events. Passive anchors are permanently inactive by construction. Native finite fanout reconstructs anchored modules, not reusable autonomous constructors. No autonomous reproduction or independent intelligence is demonstrated.
