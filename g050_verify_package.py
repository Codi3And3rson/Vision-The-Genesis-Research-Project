"""Independent G-050 package audit: pinned sources, native event replay and full recomputation."""
from __future__ import annotations
import argparse
import hashlib
import json
from pathlib import Path
from genesis_kernel import Universe,digest
from g016_port import token
from g050_nand import (ROOT,KERNEL_SHA,EDGES,BITS,EXPECTED,INITIAL_OBSERVATION,
                       NATIVE_REWRITES,experiments,initialize)


def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def replay(w,bits):
    u=Universe.from_state(w['initial_state'])
    assert w['input_bits']==bits
    assert len(u.agents)==8 and u.tick==0
    assert u.active_pairs()==[(1,2)]
    assert w['initial_observation']==token(u,(4,1))==INITIAL_OBSERVATION
    assert [u.agents[2],u.agents[6]]==[{'G':'gamma','D':'delta'}[x] for x in bits]
    assert w['source_pair']==[1,2] and w['register_role_agent']==4
    assert w['receiver_role_agent']==3
    original=set(u.agents);born_at={};parents={(1,2):None}
    previous=digest(u.state())
    actual_hits=[]
    for i,event in enumerate(w['events']):
        assert event['event']==i
        pair=tuple(event['pair'])
        previously=[tuple(p) for p in u.active_pairs()]
        assert pair in previously
        assert event['symbols_before']==[u.agents[x] for x in pair]
        assert event['before_sha256']==previous
        assert event['activation_parent']==parents[pair]
        if i==0:assert pair==(1,2) and parents[pair] is None
        else:
            parent=event['activation_parent']
            assert isinstance(parent,int) and 0<=parent<i
            while parent!=0:
                parent= w['events'][parent]['activation_parent']
                assert isinstance(parent,int) and 0<=parent<i
        if 3 in pair:
            other=next(x for x in pair if x!=3)
            assert other not in original and other in born_at
            assert u.agents[other]=={'G':'gamma','D':'delta'}[EXPECTED[bits]]
            actual_hits.append({'event':i,'carrier_symbol':u.agents[other],
                                'carrier_bit':EXPECTED[bits],'carrier_id':other,
                                'native_born':True,'birth_event':born_at[other],
                                'activation_parent':parents[pair],
                                'receiver_symbol':'delta'})
        first=u.next_id
        rule=u.rewrite(*pair)
        assert event['rule']==rule
        born=list(range(first,u.next_id))
        assert born==event['born_ids']
        for node in born:born_at[node]=i
        activated=[tuple(p) for p in u.active_pairs() if tuple(p) not in previously]
        assert [list(p) for p in activated]==event['new_active_pairs']
        for p in activated:
            assert p not in parents
            parents[p]=i
        previous=digest(u.state())
        assert previous==event['after_sha256']
    assert u.active_pairs()==[]
    assert u.tick==w['native_rewrites']==NATIVE_REWRITES[bits]
    assert w['native_births']==len(born_at)==u.next_id-9
    assert w['receiver_events']==actual_hits and len(actual_hits)==1
    assert w['terminal_bit']==EXPECTED[bits]
    assert w['terminal_observation']==token(u,(4,1))=={
        'status':'linked','symbol':{'G':'gamma','D':'delta'}[EXPECTED[bits]],
        'peer_port':0}
    assert 4 in u.agents and u.agents[4]=='delta'
    peer=u.wires[(4,1)]
    assert peer[0] in born_at and peer[1]==0
    assert w['final_peer']==list(peer) and w['final_peer_native_born']
    assert w['terminal_agent_count']==len(u.agents)
    assert w['fuel_remaining']==u.fuel and w['initial_fuel']==u.fuel+u.tick
    assert w['final_state']==u.state() and w['final_sha256']==digest(u.state())
    assert w['runtime_host_agent_allocations']==0 and w['runtime_host_connects']==0
    return len(w['events'])


def verify(*,full=False):
    mf=json.loads((ROOT/'G050_FILE_MANIFEST.json').read_text())
    assert mf['release']=='G-050' and mf['excluded']=='G050_FILE_MANIFEST.json'
    assert mf['count']==len(mf['files'])
    for name,hash_value in mf['files'].items():
        assert sha(ROOT/name)==hash_value,('G050 checksum mismatch',name)
    inherited=json.loads((ROOT/'G049_FILE_MANIFEST.json').read_text())
    assert len(inherited['files'])==515
    for name,hash_value in inherited['files'].items():
        assert sha(ROOT/name)==hash_value,('Inherited G049 checksum mismatch',name)
    assert sha(ROOT/'G049_FILE_MANIFEST.json')==mf['files']['G049_FILE_MANIFEST.json']
    founding=json.loads((ROOT/'SOURCE_INTEGRITY_0_37.json').read_text())
    assert len(founding['python_files'])==120
    for name,hash_value in founding['python_files'].items():
        assert sha(ROOT/name)==hash_value,('Founding source modified',name)
    assert sha(ROOT/'genesis_kernel.py')==KERNEL_SHA
    d=json.loads((ROOT/'g050_results.json').read_text())
    assert d['objective']=='G-050'
    assert d['kernel_sha256']==KERNEL_SHA
    assert d['initial_agent_count']==8 and d['initial_wire_count']==9
    assert d['initial_active_pairs']==1
    assert d['variable_initial_symbols']==[2,6]
    assert d['native_carrier_truth_table']==EXPECTED
    assert d['register_terminal_truth_table']==EXPECTED
    assert d['all_four_initial_wire_geometries_identical']
    assert d['register_initial_readout_identical']
    assert d['strict_native_only_after_initialization']
    assert d['runtime_host_agent_allocations']==0 and d['runtime_host_connects']==0
    assert d['compositional_logic_demonstrated']
    assert not d['xor_demonstrated']
    assert not d['independent_new_entropy_demonstrated']
    assert not d['open_ended_native_assembly_demonstrated']
    assert not d['autonomous_intelligence_demonstrated']
    w=d['four_case_witnesses']
    initial=[w[b]['initial_state'] for b in BITS]
    assert all(x['wires']==initial[0]['wires'] for x in initial)
    assert all(x['capacity']==initial[0]['capacity'] and x['fuel']==initial[0]['fuel'] for x in initial)
    for i in range(8):
        if i not in (1,5):assert all(x['agents'][i]==initial[0]['agents'][i] for x in initial)
    total=sum(replay(w[bits],bits) for bits in BITS)
    assert total==d['total_archived_native_rewrites']==37
    assert d['robustness']['scheduler_relabel_comparisons']==384
    assert d['robustness']['random_unrelabelled_trials']==160
    assert d['robustness']['failed']==0
    ctr=d['controls']
    for b in BITS:
        assert ctr['source_disabled'][b]['native_rewrites']==0
        assert ctr['source_disabled'][b]['initial_observation']==INITIAL_OBSERVATION
        assert ctr['receiver_disconnected'][b]['receiver_events']==[]
        assert ctr['receiver_disconnected'][b]['terminal_observation']==INITIAL_OBSERVATION
        assert ctr['register_disconnected'][b]['terminal_observation']=={'status':'free'}
    if full:
        fresh=experiments()
        assert json.loads(json.dumps(fresh))==d,'G050 full recomputation differs from archive'
    return {'release':'G-050','hashed_release_files':mf['count'],
            'inherited_G049_files_unchanged':len(inherited['files'])+1,
            'founding_python_modules_unchanged':len(founding['python_files']),
            'independent_native_rewrites_replayed':total,
            'truth_table':d['native_carrier_truth_table'],
            'scheduler_relabel_checkpoints':d['robustness']['scheduler_relabel_comparisons'],
            'random_schedule_checkpoints':d['robustness']['random_unrelabelled_trials'],
            'full_recomputation':full}


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--full',action='store_true')
    args=parser.parse_args()
    print(json.dumps(verify(full=args.full),indent=2,sort_keys=True))

if __name__=='__main__':main()
