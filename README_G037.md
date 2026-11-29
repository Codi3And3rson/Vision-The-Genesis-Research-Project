# Genesis Seed 0.37 — G-037 Selected-Successor Decoder Coupling

**Result:** All four two-symbol words `GG`, `GD`, `DG`, `DD` produce **four distinct terminal receiver observations** through unchanged native rewrite laws. The receiver survives all four. **This is not a reusable decoder:** GD and DG output connections become principal-locked, and no third input gate opens.

## Reproduce (Python standard library)

```sh
python -m unittest -q test_g037
python g037_coupling.py verify --report g037_results.json
python g037_coupling.py verify --report g037_results.json --full
python g037_verify_package.py --full
```

Full regression groups:

```sh
python -m unittest -q test_genesis test_explorer test_invariant test_resilience test_recovery test_functional test_contact test_exchange test_bridge test_assimilation test_g011 test_g012 test_g013 test_g014 test_g015 test_g016 test_g017 test_g018 test_g019 test_g020
python -m unittest -q test_g021 test_g022 test_g023 test_g024 test_g025 test_g026
python -m unittest -q test_g027 test_g028 test_g029 test_g030 test_g031 test_g032 test_g033 test_g034 test_g035 test_g036 test_g037
```

## Construction and acceptance criteria

The selected circuit is **G-036 plus two pre-contact auxiliary relay wires**: original `primary` node 16 aux1 to node 14 aux2, and original `alternate` node 18 aux2 to selector node 17 aux2. This preserves both initially protected gates. A fixed three-agent packet shape is introduced externally at the single free principal port at the idealized dock, with the second message symbol varying across gamma/delta; the experimenter does not select the target from the message bit. The host still inspects two known dock principals to find the unique free one, so it has not implemented a physical, autonomous input socket.

Fixed packet symbols: `[second_input, gamma, delta]`. Eight indexed packet ports are input aux1/aux2; helper principal/aux1/aux2; neutral principal/aux1/aux2. Connections: `[(1,5), (3,6), (4,7)]`.

| Word | Second receiver observation | Mutable? | Third gate? |
|---|---|---|---|
| GG | gamma aux2 | Yes | No |
| GD | delta principal0 | **No** | No |
| DG | gamma principal0 | **No** | No |
| DD | gamma aux1 | Yes | No |

Each input packet and contact is created by the laboratory. Every subsequent transformation is native `Universe.rewrite`. This is a finite preconstructed terminal code, not indefinite or autonomous memory.

## Files

- `g037_coupling.py`: constructing two relays; first and second contacts; full truth table; 6,192 packet design survey; 50 paired robustness conditions; no-relay/one-relay ablations; native rewrite replay; report recomputation.
- `test_g037.py`: 30 focused tests for positive findings and known failures.
- `g037_results.json`: replayable four-word histories and numerical experiments.
- `genesis_0_37_report.md`: scientific interpretation, all limits and control results.
- `SOURCE_INTEGRITY_0_36.json`: SHA-256 preservation of all inherited Python modules.
- `G037_FILE_MANIFEST.json`: SHA-256 of release files, excluding itself.
- `g037_verify_package.py`: verifies all integrity hashes and native evidence.

**Suggested G-038 objective:** Preserve all four two-symbol distinctions while converting GD/DG principal locks into mutable output states through native computation, and expose a third input gate without host-side reconstruction.
