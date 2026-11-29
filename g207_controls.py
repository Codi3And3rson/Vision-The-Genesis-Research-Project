"""G-207 detector controls: structural turnover is not input-interface reuse.

Closed G-064 oscillators are native positive controls for exact regeneration.
The G-206 two-cell apparatus is a native negative control for equating a second
operation with renewal: its second operation spends untouched original stock.
"""
from collections import Counter
import hashlib
import json
from pathlib import Path

from genesis_kernel import ARITY, Universe
from g064_recurrence import mapping, verify_mapping
from g206_controls import control_certificate, verify_control

ROOT = Path(__file__).resolve().parent
SCHEMA = "genesis-g207-restoration-controls-v1"


def _closed(u):
    u.validate()
    assert len(u.wires) == sum(ARITY[s] + 1 for s in u.agents.values())


def _read_source():
    data = (ROOT / "g064_results.json").read_bytes()
    return json.loads(data), hashlib.sha256(data).hexdigest()


def oscillator_certificate(witness_index):
    source, _ = _read_source()
    witness = source["witnesses"][witness_index]
    initial = witness["initial"]
    u = Universe.from_state(initial)
    trace, events, cycles = [], [], []
    # The retained first two G-064 cycles are a selected native schedule.
    # No arbitrary-schedule robustness or input-serving behavior is inferred.
    for cycle in witness["long_run"]["records"][:2]:
        before = Universe.from_state(u.state())
        originals = set(u.agents)
        for record in cycle["trace"]:
            pair = record["pair"]
            old = set(u.agents)
            rule = u.rewrite(*pair)
            trace.append(pair)
            events.append({"pair": pair, "rule": rule,
                           "born": sorted(set(u.agents) - old),
                           "consumed": sorted(old - set(u.agents))})
            _closed(u)
        actual_map = mapping(before, u)
        assert actual_map is not None and not originals & set(u.agents)
        cycles.append({"end": len(trace), "state": u.state(),
                       "mapping": sorted([a, b] for a, b in actual_map.items()),
                       "original_survivors": sorted(originals & set(u.agents)),
                       "full_turnover": True})
    return {"source_witness": witness_index, "initial": initial,
            "trace": trace, "events": events, "cycles": cycles, "final": u.state(),
            "closed_structural_restoration": True,
            "exposed_input_slots": 0, "input_reuse_demonstrated": False}


def reserve_certificate():
    cert = control_certificate(True, True)
    u = Universe.from_state(cert["initial"])
    originals = set(cert["labels"]["module_cells"])
    run = cert["runs"][0]
    second = cert["labels"]["second_input"]
    snapshots = []
    second_partner = None
    for index, pair in enumerate(run["trace"]):
        if second in pair:
            second_partner = pair[0] if pair[1] == second else pair[1]
            untouched = sorted(originals & set(u.agents))
        u.rewrite(*pair)
        snapshots.append({"event": index, "remaining_original_cells": sorted(originals & set(u.agents))})
    assert second_partner is not None
    return {"source": cert, "snapshots": snapshots,
            "second_partner": second_partner,
            "untouched_original_cells_before_second": untouched,
            "second_spends_original_reserve": second_partner in untouched,
            "full_turnover_before_second": not untouched,
            "input_interface_restoration_demonstrated": False}


def verify_oscillator(cert, source):
    index = cert["source_witness"]
    assert type(index) is int and index in (0, 1)
    witness = source["witnesses"][index]
    assert cert["initial"] == witness["initial"]
    expected_pairs = [record["pair"] for cycle in witness["long_run"]["records"][:2]
                      for record in cycle["trace"]]
    assert cert["trace"] == expected_pairs and len(expected_pairs) == 8
    assert len(cert["events"]) == 8 and len(cert["cycles"]) == 2
    u = Universe.from_state(cert["initial"])
    original = Universe.from_state(u.state())
    for index, pair in enumerate(expected_pairs):
        assert tuple(pair) in u.active_pairs()
        before_ids = set(u.agents)
        rule = u.rewrite(*pair)
        _closed(u)
        assert cert["events"][index] == {
            "pair": pair, "rule": rule,
            "born": sorted(set(u.agents) - before_ids),
            "consumed": sorted(before_ids - set(u.agents)),
        }
        if (index + 1) % 4 == 0:
            cycle = cert["cycles"][index // 4]
            assert cycle["end"] == index + 1 and cycle["state"] == u.state()
            pairs_map = cycle["mapping"]
            actual_map = dict(pairs_map)
            assert len(pairs_map) == len(actual_map) == len(original.agents)
            assert verify_mapping(original, u, actual_map)
            survivors = sorted(set(original.agents) & set(u.agents))
            assert not survivors and cycle["original_survivors"] == survivors
            assert cycle["full_turnover"] is True
            original = Universe.from_state(u.state())
    assert cert["final"] == u.state()
    assert len(u.agents) == 4 and len(u.wires) == 12
    assert cert["closed_structural_restoration"] is True
    assert cert["exposed_input_slots"] == 0 and cert["input_reuse_demonstrated"] is False
    return {"closed_oscillators": 1, "closed_restoration_cycles": 2,
            "closed_steps": 8, "closed_full_turnover_cycles": 2}


def verify_reserve(cert):
    source = cert["source"]
    inherited = verify_control(source)
    assert source["first_on"] is True and source["second_on"] is True
    original_cells = set(source["labels"]["module_cells"])
    second = source["labels"]["second_input"]
    u = Universe.from_state(source["initial"])
    run = source["runs"][0]
    expected_snapshots = []
    untouched, partner = None, None
    for index, pair in enumerate(run["trace"]):
        assert tuple(pair) in u.active_pairs()
        if second in pair:
            partner = next(a for a in pair if a != second)
            untouched = sorted(original_cells & set(u.agents))
        u.rewrite(*pair)
        expected_snapshots.append({"event": index,
                                   "remaining_original_cells": sorted(original_cells & set(u.agents))})
    assert cert["snapshots"] == expected_snapshots
    assert len(untouched) == 1 and partner == untouched[0]
    assert cert["second_partner"] == partner
    assert cert["untouched_original_cells_before_second"] == untouched
    assert cert["second_spends_original_reserve"] is True
    assert cert["full_turnover_before_second"] is False
    assert cert["input_interface_restoration_demonstrated"] is False
    # The event totals count each retained native certificate once. The explicit
    # selected-run ledger is a second observation of one of these four traces.
    return {"reserve_negative_controls": 1, "reserve_runs": inherited["runs"],
            "reserve_steps": inherited["steps"], "reserve_second_contacts": 4}


def run_controls():
    source, source_hash = _read_source()
    oscillators = [oscillator_certificate(i) for i in (0, 1)]
    reserve = reserve_certificate()
    counts = Counter()
    for cert in oscillators:
        counts.update(verify_oscillator(cert, source))
    counts.update(verify_reserve(reserve))
    counts["total_certificate_steps"] = counts["closed_steps"] + counts["reserve_steps"]
    return {"schema": SCHEMA, "g064_source_sha256": source_hash,
            "oscillators": oscillators, "reserve": reserve, "summary": dict(counts)}


def audit_controls(data):
    source, source_hash = _read_source()
    assert data["schema"] == SCHEMA and data["g064_source_sha256"] == source_hash
    assert [c["source_witness"] for c in data["oscillators"]] == [0, 1]
    counts = Counter()
    for cert in data["oscillators"]:
        counts.update(verify_oscillator(cert, source))
    counts.update(verify_reserve(data["reserve"]))
    counts["total_certificate_steps"] = counts["closed_steps"] + counts["reserve_steps"]
    assert data["summary"] == dict(counts)
    return dict(counts)


if __name__ == "__main__":
    print(json.dumps(run_controls()["summary"], indent=2))
