# Genesis G-211 — Complete Gate Copying and Input Readiness

An eleven-event native witness restores the complete core/helper/three-port-gate module at the next identical six-delta packet. No gate bank or runtime rewiring is used. Strict protection nevertheless fails: the next packet's gate-copy entry can become active after one event, before restoration. The main header alone is not the whole input interface.

Run from the package root with Python and its standard library:

```powershell
python -S g211_probe.py
python -S -m unittest -v test_g211_probe test_g211_copy_probe test_genesis
```

Run without `-O`, since checks use assertions. `g211_probe.py` checks the founding kernel hash, runs the bounded gate controls and `g211_copy_probe.py`, and writes only `g211_probe.json`. The copy probe itself writes no files. Eleven focused tests and eleven kernel/archive tests pass.

The artifact retains 51 native event records. Four-delta controls check all paths to first release or quiescence but retain only representative traces. The six-delta candidate retains two exact gate-copy orders, one complete module return, and a one-event early-entry counterexample. Full six-delta schedule enumeration is unnecessary for that negative safety result and was not performed.

[genesis_2_11_report.md](genesis_2_11_report.md) gives the five-port protocol, exact renewal evidence, all-entry readiness criterion, control results, and scope. `g211_validation.json` records reproduction and inherited artifact checks; `g211_tests.txt` contains test results. Earlier exact-inventory verifiers reject later additions, so inherited files are compared directly to their recorded hashes.
