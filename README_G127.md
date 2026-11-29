# Genesis 1.27 — G-127

Multi-Entry Phase Cover and Two-Return Synthesis. See `genesis_1_27_report.md` for proof, full scope and limitations.

Verify clean extraction: `python g127_verify_package.py`.

Reproduce in a separate working copy (Python 3, NumPy, NetworkX, libz3, C++ compiler):

```sh
g++ -O3 g127_phase.cpp -o /tmp/g127_phase
/tmp/g127_phase /tmp/g127_candidates.txt
python g127_phase_check.py
python g127_integer.py /tmp/g127_candidates.txt
python g127_cover.py
python g127_search.py /tmp/g127_candidates.txt
python g127_remaining.py /tmp/g127_candidates.txt
python g127_relaxed.py
python g127_couple.py
python -m unittest -v test_g127
```

Full SMT sweeps are separate from unit tests. All 1,044 connected saturation queries and 600 connectivity-relaxed queries returned UNSAT. The independent phase-slot enumeration and exact integer lag witnesses are abstract constraints, not native realization. No new intrinsically bounded recurrent structure was found. The C++ candidate file is generated rather than shipped; its order is used in deterministic sampling. Kernel unchanged.
