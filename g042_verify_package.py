"""G-042 independent file integrity, shadow-plan and original-kernel replay verifier."""
from __future__ import annotations
import argparse,hashlib,itertools,json
from pathlib import Path
from genesis_kernel import Universe,digest
from g040_cascade import external_packet
from g041_gate_bank import seed
from g042_address import ROOT,KERNEL_SHA,ShadowAddressPlan,run,binary_survey,schedule_survey,study
from g042_boundary import root_seed,repeat_aux_pulses,survey,fixed_principal_control

def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def replay_open_loop(archive):
    u=Universe.from_state(archive['initial_state'])
    plan=ShadowAddressPlan(); count=0
    for stage in archive['stages']:
        assert u.state()==stage['before_state']
        predicted=plan.next(stage['symbol'])
        for key,val in predicted.items():
            assert stage[key]==val,('Shadow address mismatch',stage['stage'],key)
        assert external_packet(u,predicted['gate_id'],stage['symbol'])==stage['packet_ids']
        assert u.state()==stage['contacted_state']
        for ev in stage['native_events']:
            pair=tuple(ev['pair'])
            assert pair in u.active_pairs()
            rule=u.rewrite(*pair)
            assert rule==ev['rule']
            assert digest(u.state())==ev['after_hash']
            count+=1
        assert u.state()==stage['native_final_state']
        assert digest(u.state())==stage['native_final_hash']
        assert not u.active_pairs()
    assert digest(u.state())==archive['final_hash']
    assert u.state()==archive['final_state']
    assert count==archive['native_rewrites']
    return count

def replay_fixed_aux(archive):
    u=Universe.from_state(archive['initial_state'])
    count=0
    for stage in archive['stages']:
        msg=u.new_agent('gamma');helper=u.new_agent('gamma')
        u.connect((msg,0),(helper,0))
        assert u.active_pairs()
        assert (1,1) not in u.wires
        u.connect((1,1),(msg,1))
        assert u.state()==stage['contacted_state']
        for ev in stage['events']:
            pair=tuple(ev['pair']);assert pair in u.active_pairs()
            assert u.rewrite(*pair)==ev['rule']
            assert digest(u.state())==ev['after_hash']
            count+=1
        assert u.state()==stage['final_state']
        assert (1,1) not in u.wires
    assert u.state()==archive['final_state']
    assert count==archive['native_rewrites']
    return count

def replay_principal(archive):
    u=Universe.from_state(archive['initial_state'])
    assert external_packet(u,1,'gamma')==archive['packet_ids']
    count=0
    for ev in archive['native_events']:
        pair=tuple(ev['pair']);assert pair in u.active_pairs()
        assert u.rewrite(*pair)==ev['rule']
        assert digest(u.state())==ev['after_hash']
        count+=1
    assert u.state()==archive['final_state']
    assert 1 not in u.agents
    return count

def verify(*,full=False):
    manifest=json.loads((ROOT/'G042_FILE_MANIFEST.json').read_text())
    assert manifest['excluding']=='G042_FILE_MANIFEST.json'
    assert manifest['count']==len(manifest['files'])
    for relative,checksum in manifest['files'].items():
        assert sha(ROOT/relative)==checksum,('G042 manifest',relative)
    prior=json.loads((ROOT/'G041_FILE_MANIFEST.json').read_text())
    assert prior['count']==406
    for relative,checksum in prior['files'].items():
        assert sha(ROOT/relative)==checksum,('Inherited G041 file changed',relative)
    source=json.loads((ROOT/'SOURCE_INTEGRITY_0_37.json').read_text())
    assert source['count']==120
    for relative,checksum in source['python_files'].items():
        assert sha(ROOT/relative)==checksum,('Inherited founding source changed',relative)
    assert sha(ROOT/'genesis_kernel.py')==KERNEL_SHA
    data=json.loads((ROOT/'g042_address_results.json').read_text())
    boundaries=json.loads((ROOT/'g042_boundary_results.json').read_text())
    assert data['kernel_sha256']==KERNEL_SHA
    first=replay_open_loop(data['native_trace'])
    long=replay_open_loop(data['unary_40_trace'])
    aux=replay_fixed_aux(boundaries['repeated_dock_32'])
    principal=replay_principal(boundaries['fixed_principal_control'])
    assert (first,long,aux,principal)==(19,121,32,4)
    assert data['unary_100_summary']=={k:v for k,v in run('G'*100,check_after=True).items() if k!='stages'}
    assert data['binary_survey']['depths']['8']['completed']==110
    assert data['binary_survey']['depths']['8']['distinct_fixed_root_readouts']==2
    assert data['scheduler_survey']['counts']['checks']==248
    assert not data['relabeling_control']['shadow_address_matches_relabelled_target']
    counts=boundaries['counts']
    assert counts['two_branch_designs']==3056
    assert counts.get('seed_changed',0)==0
    assert counts.get('both_branches_release_fixed_port',0)==0
    assert counts.get('both_released_distinct_dock_tokens',0)==0
    assert boundaries['repeated_dock_32']['seed_interior_identical']
    if full:
        assert data==study()
        assert boundaries==json.loads(json.dumps(survey()))
    return {'experiment':'G-042','manifest_files_hashed':manifest['count'],
            'inherited_G041_files_unchanged':len(prior['files']),
            'founding_Python_source_modules_unchanged':len(source['python_files']),
            'native_events_replayed':first+long+aux+principal,
            'open_loop_address_witnesses_replayed':2,
            'open_loop_100_gamma_complete':True,
            'eight_bit_complete':110,'eight_bit_possible':256,
            'restricted_aux_designs':counts['two_branch_designs'],
            'fixed_dock_two_symbol_native_memory_demonstrated':False,
            'internal_graph_search_for_target_selection':False,
            'host_address_calculation_and_contact_remain':True,
            'full_recomputation':full}

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--full',action='store_true');a=p.parse_args()
    print(json.dumps(verify(full=a.full),indent=2,sort_keys=True))
