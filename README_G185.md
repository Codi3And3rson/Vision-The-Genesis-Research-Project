# Genesis Seed 1.85 — G-185

Extract into a new directory. From that directory run (Python standard library only):

```powershell
python -S g185_verify_package.py
python -S -m unittest test_g185 test_g184
python -S g185_demo.py
python -S g185_demo.py --machine
```

The last command also replays the large 12,183-interaction machine certificate and may be substantially slower. The demonstration regenerates the complete 198-root depth-eight closure search and the 262 fair round histories. For optional experimental regeneration in a **working copy** (not the immutable verified archive):

```powershell
python -S g185_research.py small
python -S g185_research.py screen
python -S g185_closure.py
python -S g185_research.py machine
```

See `genesis_1_85_report.md` for exact scope and limitations. Transient epsilon-pair emission is not reproduction of nonvanishing daughters. No kernel changes.
