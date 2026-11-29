# Genesis 1.74 — G-174

Extract the cumulative ZIP to a new directory. Python standard library only for these commands:

```powershell
python -S g174_verify_package.py
python -S g174_demo.py
python -S -m unittest test_g174 test_g173 test_g172 test_g171 test_g170
```

The default demo regenerates core decisions, replays their relaxed witnesses, verifies quota-relief witnesses, rebuilds candidate parent phases, reruns selected exact endpoint searches, replays six daughter continuations, and recomputes the 12 exact deficits. It does not rewrite files. For full generation, in a separate working copy run `python -S g174_research.py` then `python -S g174_deficit.py`; these rewrite the five evidence JSON files. See genesis_1_74_report.md for proof scope and limitations. The founding kernel is unchanged. Exact reproduction remains unresolved.
