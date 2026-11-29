"""Independent G-043 manifest verification and original-kernel event replay."""
from __future__ import annotations
import argparse
import hashlib
import json
from pathlib import Path
from genesis_kernel import Universe, digest
from g043_service import ROOT,KERNEL_SHA,packet_contact,SHAPES,study


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def _replay_events(u, record):
    count=0
    for event in record['native_events']:
        pair=tuple(event['pair'])
        assert pair in u.active_pairs(),('Not active',pair)
        assert u.rewrite(*pair)==event['rule'],('Rule mismatch',pair)
        assert digest(u.state())==event['after_hash'],('Rewritten state mismatch',pair)
        count+=1
    assert u.state()==record['final_state']
    assert not u.active_pairs()
    return count


def replay_witness(item):
    u=Universe.from_state(item['initial_state'])
    p=item['packet']
    ports=tuple(tuple(a) for a,b in p['host_contacts'])
    assert packet_contact(u,ports,item['symbol'],item['helpers'],
                          tuple(map(tuple,item['shape'])),mode=item['mode'])==p
    assert u.state()==item['contacted_state']
    count=_replay_events(u,item)
    assert count==item['native_rewrites']
    return count


def replay_clock(item):
    u=Universe.from_state(item['initial_state'])
    if item['input']!='sham':
        packet=item['packet']
        ports=tuple(tuple(a) for a,b in packet['host_contacts'])
        assert packet_contact(u,ports,item['input'],('gamma','gamma'),
                              ((1,4),),mode='two_aux_root')==packet
    assert u.state()==item['contacted_state']
    return _replay_events(u,item)


def replay_packet_only(item):
    u=Universe.from_state(item['initial_state'])
    msg,a,b=[u.new_agent('gamma') for _ in range(3)]
    u.connect((a,0),(b,0))
    assert u.state()==item['contacted_state']
    return _replay_events(u,item)


def replay_repeated_two_aux(item):
    u=Universe.from_state(item['initial_state'])
    total=0
    for stage in item['stages']:
        packet=stage['packet']
        ports=tuple(tuple(a) for a,b in packet['host_contacts'])
        assert packet_contact(u,ports,'gamma',('gamma','gamma'),
                              ((0,1),),mode='two_aux_root')==packet
        assert u.state()==stage['contacted_state']
        count=_replay_events(u,stage)
        assert count==stage['native_rewrites']==1
        total+=count
        assert all(p not in u.wires for p in ports)
    assert u.state()==item['final_state']
    assert total==item['total_native_rewrites']
    return total


def verify(*,full=False):
    manifest=json.loads((ROOT/'G043_FILE_MANIFEST.json').read_text())
    assert manifest['experiment']=='G-043'
    assert manifest['excluding']=='G043_FILE_MANIFEST.json'
    assert manifest['count']==len(manifest['files'])
    for rel,expected in manifest['files'].items():
        assert sha(ROOT/rel)==expected,('G043 integrity',rel)
    prior=json.loads((ROOT/'G042_FILE_MANIFEST.json').read_text())
    assert len(prior['files'])==415
    for rel,expected in prior['files'].items():
        assert sha(ROOT/rel)==expected,('G042 inherited altered',rel)
    early=json.loads((ROOT/'SOURCE_INTEGRITY_0_37.json').read_text())
    assert early['count']==120
    for rel,expected in early['python_files'].items():
        assert sha(ROOT/rel)==expected,('G037 inherited altered',rel)
    assert sha(ROOT/'genesis_kernel.py')==KERNEL_SHA
    data=json.loads((ROOT/'g043_service_results.json').read_text())
    assert data['kernel_sha256']==KERNEL_SHA
    assert data['partial_matching_shapes']==232
    assert data['two_symbol_designs_total']==2784
    assert data['full_reusable_native_interface_found'] is False
    assert data['nonquiescent_clock_control']['internal_clock_is_independent_of_input']
    rewrites=sum(replay_witness(x) for x in data['witnesses'].values())
    rewrites+=sum(replay_clock(x) for x in data['nonquiescent_clock_control']['cases'].values())
    rewrites+=replay_packet_only(data['packet_only_sham'])
    rewrites+=replay_repeated_two_aux(data['repeated_two_aux_32'])
    assert rewrites==46
    for mode in ('two_aux_root','two_aux_distinct','aux_and_principal'):
        stats=data['summaries'][mode]
        assert stats['two_symbol_designs']==928
        assert stats['valid_designs']==900
        assert stats.get('candidate_fixed_two_port_reusable_decoder',0)==0
    assert data['summaries']['two_aux_root']['trials_natively_splicing_fixed_ports']==36
    assert data['summaries']['two_aux_distinct']['trials_natively_splicing_fixed_ports']==36
    assert data['summaries']['aux_and_principal']['trials_consuming_original_agent']==1800
    if full:
        assert data==json.loads(json.dumps(study())), 'Independent full recomputation disagrees with archive'
    return {'experiment':'G-043','manifest_files_hashed':manifest['count'],
            'inherited_G042_files_unchanged':len(prior['files']),
            'founding_python_source_files_unchanged':early['count'],
            'native_rewrite_events_independently_replayed':rewrites,
            'two_contact_packet_designs_searched':data['two_symbol_designs_total'],
            'valid_designs_per_geometry':900,
            'fixed_port_reusable_binary_service_demonstrated':False,
            'two_aux_native_splice_trials_per_geometry':36,
            'mixed_contact_consumed_original_gate_trials':1800,
            'full_recomputation':full}

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--full',action='store_true');a=p.parse_args()
    print(json.dumps(verify(full=a.full),sort_keys=True,indent=2))
