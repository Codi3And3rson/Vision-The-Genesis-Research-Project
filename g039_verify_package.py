"""Reproducible G-039 package integrity, native event replay and optional surveys."""
from __future__ import annotations
import argparse
import hashlib
import json
from pathlib import Path

from genesis_kernel import digest
from g039_diversion import (ROOT, KERNEL_SHA, truth, release_sweep,
                            packet_sweep, robustness, controls, replay_stage)


def sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def verify(*, full=False):
    manifest=json.loads((ROOT/'G039_FILE_MANIFEST.json').read_text())
    assert manifest['excluding']=='G039_FILE_MANIFEST.json'
    for rel,expected in manifest['files'].items():
        assert sha(ROOT/rel)==expected,('manifest hash mismatch',rel)
    assert len(manifest['files'])==manifest['count']
    assert sha(ROOT/'genesis_kernel.py')==KERNEL_SHA
    old=json.loads((ROOT/'SOURCE_INTEGRITY_0_37.json').read_text())
    assert len(old['python_files'])==old['count']==120
    for rel,expected in old['python_files'].items():
        assert sha(ROOT/rel)==expected,('inherited module changed',rel)
    archived=json.loads((ROOT/'g039_results.json').read_text())
    assert archived['kernel_sha256']==KERNEL_SHA
    current=truth(trace=True)
    assert current==archived['witness']
    for word,row in current['rows'].items():
        x=row['history'];s=x['states'];e=x['native_events'];z=row['third']
        assert replay_stage(s['first_contacted'],e['first'],s['first_final']),word
        assert replay_stage(s['second_contacted'],e['second'],s['second_final']),word
        assert replay_stage(z['states']['contacted'],z['native_events'],z['states']['final']),word
        assert z['final_hash']==digest(z['states']['final'])
    assert current['eight_distinct_terminal_codes']
    assert current['all_third_native_port1_changes']
    assert current['all_first_stage_release']
    assert current['all_second_stage_third_gate_available']
    assert current['all_second_native_port2_changes']
    assert current['all_third_port2_unchanged']
    assert current['four_second_distinct']
    assert current['mutable_first_port_after_third']==4
    assert current['principal_locks_second_port']==4
    assert controls()==archived['controls']
    if full:
        assert release_sweep()==archived['prelock_bridge_sweep']
        assert packet_sweep()==archived['third_packet_sweep']
        assert robustness()==archived['schedule_and_relabel_robustness']
    return {'experiment':'G-039','manifest_files_verified':len(manifest['files']),
            'inherited_modules_preserved':len(old['python_files']),
            'eight_native_three_message_histories_replayed':len(current['rows']),
            'original_kernel_unchanged':True,
            'terminal_codes':len(current['rows']),
            'full_surveys_recomputed':full,
            'newly_exposed_gate_after_second_only':False,
            'autonomous_continuation_demonstrated':False}


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--full',action='store_true',help='Recompute all bounded searches and schedule/relabel tests')
    args=p.parse_args()
    print(json.dumps(verify(full=args.full),indent=2))
