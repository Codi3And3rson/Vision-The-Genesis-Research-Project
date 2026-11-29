"""G-046 independent release checks; reconstruct host actions and replay native events."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

from genesis_kernel import Universe, digest
from g046_boundary import (ROOT,KERNEL_SHA,seed,attach,seed_core,study,
                           contrast_with_moving_gate)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def replay_events(u, events):
    n=0
    for e in events:
        pair=tuple(e['pair'])
        assert pair in u.active_pairs(),('Inactive alleged native pair',pair)
        assert u.rewrite(*pair)==e['rule'],('Native rule mismatch',pair)
        assert digest(u.state())==e['after_hash'],('Native event hash mismatch',pair)
        n+=1
    assert not u.active_pairs(),('Recorded native trace is incomplete')
    return n


def replay_witness(w):
    u,spec=seed(w['mode']);spec['mode']=w['mode']
    assert u.state()==w['initial_state']
    packet=attach(u,spec,w['bit'],tuple(w['helpers']),
                  tuple(tuple(x) for x in w['shape']),w['variant'])
    assert packet==w['packet']
    assert u.state()==w['contacted_state']
    n=replay_events(u,w['native_events'])
    assert n==w['native_rewrites']
    assert digest(u.state())==w['terminal_state_hash']
    assert u.state()==w['final_state']
    return n


def replay_ambient(data):
    u,spec=seed('one_aux')
    a,b=u.new_agent('gamma'),u.new_agent('gamma')
    u.connect((a,0),(b,0))
    u.connect((a,1),(spec['bridge'],2))
    u.connect((b,2),(spec['register'],0))
    initial=u.state()
    total=0
    for symbol,case in data['cases'].items():
        assert case['initial_state']==initial
        v=Universe.from_state(initial)
        if symbol=='none':assert case['packet'] is None
        else:
            meta=dict(spec,mode='one_aux')
            assert attach(v,meta,symbol,('gamma','gamma'),(),variant='aux')==case['packet']
        assert v.state()==case['contacted_state']
        n=replay_events(v,case['native_events'])
        assert n==case['native_rewrites']==1
        assert v.state()==case['final_state']
        assert json.loads(json.dumps(seed_core(v,spec['docks'])))==case['core_after']
        total+=n
    assert data['cases']['none']['core_after']==data['cases']['gamma']['core_after']
    assert data['cases']['none']['core_after']==data['cases']['delta']['core_after']
    return total


def replay_repeated(data):
    u,spec=seed('two_aux_same')
    assert u.state()==data['initial_state']
    core=seed_core(u,spec['docks']); meta=dict(spec,mode='two_aux_same')
    total=0
    for k,stage in enumerate(data['stages'],start=1):
        assert stage['stage']==k
        assert all(p not in u.wires for p in spec['docks'])
        packet=attach(u,meta,'gamma',('gamma','gamma'),((0,1),),'two_aux')
        assert packet==stage['packet']
        assert u.state()==stage['contacted_state']
        n=replay_events(u,stage['events'])
        assert n==stage['native_rewrites']==1
        assert u.state()==stage['final_state']
        assert all(p not in u.wires for p in spec['docks'])
        assert seed_core(u,spec['docks'])==core
        total+=n
    assert u.state()==data['final_state']
    assert total==data['native_rewrites']==data['length']==64
    return total


def verify(full=False):
    manifest=json.loads((ROOT/'G046_FILE_MANIFEST.json').read_text())
    assert manifest['experiment']=='G-046'
    assert manifest['excluded']=='G046_FILE_MANIFEST.json'
    assert manifest['count']==len(manifest['files'])
    for rel,expected in manifest['files'].items():
        assert sha(ROOT/rel)==expected,('G046 file integrity',rel)
    prior=json.loads((ROOT/'G045_FILE_MANIFEST.json').read_text())
    assert len(prior['files'])==443
    for rel,expected in prior['files'].items():
        assert sha(ROOT/rel)==expected,('G045 inherited file modified',rel)
    founding=json.loads((ROOT/'SOURCE_INTEGRITY_0_37.json').read_text())
    assert len(founding['python_files'])==120
    for rel,expected in founding['python_files'].items():
        assert sha(ROOT/rel)==expected,('Founding module modified',rel)
    assert sha(ROOT/'genesis_kernel.py')==KERNEL_SHA
    record=json.loads((ROOT/'g046_boundary_results.json').read_text())
    assert record['experiment']=='G-046 fixed-port noninterference'
    assert record['kernel_sha256']==KERNEL_SHA
    survey=record['survey']
    assert survey['complete_family'] and survey['configs']==8
    assert survey['total_designs']==15936 and survey['total_trials']==31872
    assert survey['strict_binary_services']==0
    assert survey['counterexamples_to_stable_core']==0
    assert all(v.get('strict_binary_service_candidates',0)==0 for v in survey['cohorts'].values())
    total=sum(replay_witness(w) for w in record['witnesses'].values())
    total+=replay_ambient(record['ambient_clock_controls'])
    total+=replay_repeated(record['repeated_fixed_port_activity'])
    assert contrast_with_moving_gate()==record['moving_gate_contrast']
    assert record['moving_gate_contrast']['old_gate_was_consumed']
    assert not record['stable_port_binary_native_memory']
    assert not record['host_free_autonomous_fixed_boundary']
    if full:
        regenerated=study(full=True)
        assert json.loads(json.dumps(regenerated))==record,('G046 full recomputation mismatch')
    return {'experiment':'G-046','manifest_files':manifest['count'],
            'inherited_G045_files_unchanged':len(prior['files']),
            'founding_modules_unchanged':len(founding['python_files']),
            'bounded_designs':survey['total_designs'],'single_symbol_trials':survey['total_trials'],
            'native_events_replayed':total,'stable_core_counterexamples':0,
            'strict_reusable_binary_services':0,
            'fixed_physical_dock_solution':False,
            'full_recomputation':full}


if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('--full',action='store_true')
    args=a.parse_args()
    print(json.dumps(verify(full=args.full),indent=2,sort_keys=True))
