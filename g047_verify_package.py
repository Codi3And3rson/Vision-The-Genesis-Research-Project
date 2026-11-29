"""Independent G-047 verifier: replay host contacts, native rewrites, and
explicit external boundary retargets. Verify ancestry and SHA-256 manifest.
"""
from __future__ import annotations
import argparse
import hashlib
import json
from pathlib import Path
from genesis_kernel import Universe, digest
from g045_binary_pointer import packet,read_bit,KERNEL_SHA
from g047_service import (ROOT,SERVICE_ADDRESS,BoundaryToken,study,
                          frozen_token_control,no_contact_control,wrong_root_control)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def replay(w):
    u=Universe.from_state(w['initial_state'])
    root=w['root_id']
    svc=BoundaryToken.register(u,root)
    assert svc.address==w['client_address']==SERVICE_ADDRESS
    total=0
    for i,stage in enumerate(w['stages']):
        assert stage['index']==i and stage['client_address']==SERVICE_ADDRESS
        assert u.state()==stage['before_state']
        receiving=svc.resolve(u,SERVICE_ADDRESS)
        assert list(receiving)==stage['environment_contact_target']
        assert receiving[0]==w['roles'][f'gate_{i}']
        symbol={'G':'gamma','D':'delta'}[stage['bit']]
        ids=packet(u,symbol)
        assert ids==stage['host_packet_ids']
        assert u.state()==stage['prepared_state']
        reg=w['roles'][f'register_{i}']
        assert read_bit(u,reg)=='?'
        u.connect((ids[0],0),receiving)
        assert u.state()==stage['contacted_state']
        assert read_bit(u,reg)=='?'
        events=stage['native_events']
        assert len(events)==stage['native_rewrites']==3
        for e in events:
            pair=tuple(e['pair'])
            assert pair in u.active_pairs(),('Inactive event',i,pair)
            assert u.rewrite(*pair)==e['rule'],('Wrong rule',i,pair)
            svc.observe(u)  # Separate explicit environmental step.
            assert digest(u.state())==e['after_hash'],('Tampered native state',i,pair)
            ready=list(svc.ready_port) if svc.ready_port else None
            peer=list(svc.peer) if svc.peer else None
            assert ready==e['environment_ready'],('Wrong host retargeting',i,pair)
            assert peer==e['environment_peer'],('Wrong host edge observation',i,pair)
            total+=1
        assert not u.active_pairs()
        assert read_bit(u,reg)==stage['readout']==stage['bit']
        assert u.state()==stage['after_state']
        assert digest(u.state())==stage['state_sha256']
        assert list(svc.ready_port)==stage['ready_port_after']
        assert list(u.wires[(root,1)])==stage['root_peer_after']
    assert u.state()==w['final_state']
    assert total==w['native_rewrites']==w['accepted']*3
    assert svc.observations==w['environment_root_edge_reads']
    assert svc.peer_changes==w['environment_peer_changes']
    assert svc.ready_changes==w['environment_ready_changes']
    assert svc.contact_resolutions==w['contact_resolutions']
    assert svc.history==w['service_history']
    assert ''.join(read_bit(u,w['roles'][f'register_{i}'])
                   for i in range(w['accepted']))==w['input_word']
    return total


def verify(full=False):
    manifest=json.loads((ROOT/'G047_FILE_MANIFEST.json').read_text())
    assert manifest['experiment']=='G-047'
    assert manifest['excluded']=='G047_FILE_MANIFEST.json'
    assert len(manifest['files'])==manifest['count']
    for rel,expected in manifest['files'].items():
        assert sha(ROOT/rel)==expected,('G047 file hash mismatch',rel)
    inherited=json.loads((ROOT/'G046_FILE_MANIFEST.json').read_text())
    assert len(inherited['files'])==459
    for rel,expected in inherited['files'].items():
        assert sha(ROOT/rel)==expected,('G046 inherited file was modified',rel)
    founding=json.loads((ROOT/'SOURCE_INTEGRITY_0_37.json').read_text())
    assert len(founding['python_files'])==120
    for rel,expected in founding['python_files'].items():
        assert sha(ROOT/rel)==expected,('Founding Python module modified',rel)
    assert sha(ROOT/'genesis_kernel.py')==KERNEL_SHA
    data=json.loads((ROOT/'g047_service_results.json').read_text())
    assert data['kernel_sha256']==KERNEL_SHA
    assert data['service_address']==SERVICE_ADDRESS
    assert data['exhaustive_eight']['distinct_terminal_vectors']==256
    assert data['g045_equivalence_eight']['terminal_state_hashes_equal']==256
    assert data['frozen_token']['second_contact_rejected']
    assert data['wrong_root']['unwired_anchor_rejected']
    assert data['native_only_strict_fixed_port_service'] is False
    assert data['environment_token_adds_capability'] is True
    assert data['packet_and_contact_remain_host_operations'] is True
    total=replay(data['witness'])+replay(data['second_witness'])
    assert total==72
    assert frozen_token_control()==data['frozen_token']
    assert no_contact_control('gamma')==data['no_contact_gamma']
    assert no_contact_control('delta')==data['no_contact_delta']
    assert wrong_root_control()==data['wrong_root']
    if full:
        assert json.loads(json.dumps(study()))==data, 'Full recomputation differs'
    return {'release':'G-047','manifest_files':manifest['count'],
            'inherited_G046_files_unchanged':len(inherited['files']),
            'founding_python_modules_unchanged':len(founding['python_files']),
            'native_rewrites_independently_replayed':total,
            'all_eight_binary_words':256,'direct_G045_equivalent_words':256,
            'frozen_boundary_token_second_input_fails':True,
            'native_fixed_physical_dock_demonstrated':False,
            'additional_environment_rule_required':True,
            'full_recomputation':full}

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--full',action='store_true')
    args=parser.parse_args()
    print(json.dumps(verify(full=args.full),indent=2,sort_keys=True))
