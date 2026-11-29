"""G-040 verification: manifest, inherited baseline, exact native replay.

Default is modest: replay 8 three-input and 16 four-input full histories and
compare archived immutable snapshots. --full independently recomputes the
entire bounded 24,864-design search, nine-depth enumeration and robustness.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

from genesis_kernel import digest
from g040_cascade import (ROOT,KERNEL_SHA,truth,controls,second_stage_counterfactuals,
                          release_screen,robustness,replay_stage)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def verify(*,full=False):
    manifest=json.loads((ROOT/'G040_FILE_MANIFEST.json').read_text())
    assert manifest['excluding']=='G040_FILE_MANIFEST.json'
    assert manifest['count']==len(manifest['files'])
    for rel,hash_expected in manifest['files'].items():
        assert sha(ROOT/rel)==hash_expected,('G040 release hash mismatch',rel)
    assert sha(ROOT/'genesis_kernel.py')==KERNEL_SHA
    old=json.loads((ROOT/'SOURCE_INTEGRITY_0_37.json').read_text())
    assert len(old['python_files'])==old['count']==120
    for rel,hash_expected in old['python_files'].items():
        assert sha(ROOT/rel)==hash_expected,('Foundational inherited module changed',rel)
    previous=json.loads((ROOT/'G039_FILE_MANIFEST.json').read_text())
    assert previous['count']==387
    for rel,hash_expected in previous['files'].items():
        assert sha(ROOT/rel)==hash_expected,('G039 release inheritance changed',rel)

    archived=json.loads((ROOT/'g040_results.json').read_text())
    assert archived['kernel_sha256']==KERNEL_SHA
    replays=0
    native_events=0
    for depth in (3,4):
        saved=archived[f'truth_{depth}']
        recomputed=truth(depth,trace=True)
        assert recomputed==saved,('G040 witness mismatch',depth)
        assert recomputed['unique_terminal_codes']==2**depth
        assert recomputed['all_distinct']
        assert recomputed['all_staged_native_causality']
        assert recomputed['all_next_gates_released_by_native']
        assert recomputed['all_quiescent_and_receivers_survive']
        for word,row in recomputed['rows'].items():
            for stage in row['history']:
                assert replay_stage(stage['states']['contacted'],stage['native_events'],stage['states']['after_native'])
                assert stage['after_hash']==digest(stage['states']['after_native'])
                replays+=1
                native_events+=len(stage['native_events'])
            assert row['final_hash']==digest(row['final_state'])
    assert controls(4)==archived['controls']
    if full:
        for depth in range(5,10):
            current={k:v for k,v in truth(depth).items() if k!='rows'}
            assert current==archived[f'truth_{depth}_summary'],('Depth mismatch',depth)
        assert second_stage_counterfactuals()==archived['second_stage_counterfactuals']
        assert release_screen()==archived['gate_release_screen']
        assert robustness()==archived['schedule_relabel_robustness']
    return {'experiment':'G-040','release_files_verified':manifest['count'],
            'inherited_G039_files_verified':previous['count'],
            'founding_python_modules_preserved':old['count'],
            'kernel_unmodified':True,'full_native_stage_histories_replayed':replays,
            'individual_native_rewrites_replayed':native_events,
            'three_message_terminal_codes':8,'four_message_terminal_codes':16,
            'full_nine_depth_search_and_robustness_recomputed':full,
            'native_gate_release_only_after_second':True,
            'automatic_packet_manufacture_or_communication':False}


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--full',action='store_true')
    args=p.parse_args()
    print(json.dumps(verify(full=args.full),indent=2))
