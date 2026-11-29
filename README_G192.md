# Genesis G-192 — Multi-stage inverse repair and viable-trunk selection

Python standard library only. Run from the extracted archive directory.

```powershell
python -S g192_verify_package.py
python -S -m unittest test_g192 test_g191
python -S g192_demo.py
```

`python -S g192_demo.py --full` regenerates the full search and compares it with retained evidence; this is more expensive. `g192_research.py` creates the experiment evidence; `g192_audit.py` creates replay and resource-ledger evidence. These are offline experimental instruments, not changes to the kernel. Use a separate working copy when regenerating evidence.

See `genesis_1_92_report.md` for methods, results and limitations. No human execution is necessary for the reported experiments.
