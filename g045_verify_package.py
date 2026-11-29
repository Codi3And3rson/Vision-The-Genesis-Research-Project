"""G-045 independent release-integrity and literal native-event replay.

Reconstructs host packet creation and contact from archived initial states,
then invokes the original Universe.rewrite for each archived native event.
"""
from __future__ import annotations
import argparse
import hashlib
import json
from pathlib import Path
from genesis_kernel import Universe, digest
from g045_pointer import (ROOT,KERNEL_SHA,pointer,make_packet,canonical_shape,
                          local_rule_table,bounded_packet_survey,binary_survey,
                          invariance_survey,study)


def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def replay_native(u,events):
    total=0
    for e in events:
        pair=tuple(e['pair'])
        assert pair in u.active_pairs(),('Not active',pair)
        assert u.rewrite(*pair)==e['rule'],('Native rule mismatch',pair)
        assert digest(u.state())==e['after_hash'],('Native state mismatch',pair)
        total+=1
    assert not u.active_pairs(),('Unreplayed events remain')
    return total


def replay_chain(witness):
    u=Universe.from_state(witness['initial_state'])
    root=witness['roles']['root']
    initial_nodes=set(u.agents)
    total=0
    for i,s in enumerate(witness['stages']):
        assert u.state()==s['initial_state']
        assert pointer(u,root)==s['pointer_before']
        target=s['host_target_resolution']
        assert target in initial_nodes and target==witness['roles'][f'gate_{i}']
        assert s['pointer_before']['peer']==[target,1]
        ids=make_packet(u,s['bit'],witness['seed_symbol'],canonical_shape(witness['seed_symbol']))
        assert ids==s['host_packet_ids']
        assert u.state()==s['packet_prepared_state']
        u.connect((ids[0],0),(target,0))
        assert u.state()==s['contacted_state']
        assert pointer(u,root)['peer']==s['pointer_at_contact']['peer']
        n=replay_native(u,s['native_events'])
        assert n==s['native_steps'] and n==2
        assert u.state()==s['final_state']
        assert pointer(u,root)==s['pointer_after']
        assert s['correct_next_gate']
        assert pointer(u,root)['peer']==[witness['roles'][f'gate_{i+1}'],1]
        assert len(u.agents)>=2 and root in u.agents
        total+=n
    assert u.state()==witness['final_state']
    assert total==witness['native_rewrites']
    return total


def replay_controls(c,seed_symbol):
    sham=c['sham'];root=sham['initial_state']['agents'][0][0]
    u=Universe.from_state(sham['initial_state'])
    assert make_packet(u,seed_symbol,seed_symbol,canonical_shape(seed_symbol))==sham['packet_ids']
    assert u.state()==sham['after_host_packet_state']
    assert not u.active_pairs()
    assert sham['pointer_unchanged']
    dec=c['disconnected_activity']
    u=Universe.from_state(dec['initial_state'])
    assert u.new_agent(seed_symbol)==dec['decoy_gate']
    assert make_packet(u,seed_symbol,seed_symbol,canonical_shape(seed_symbol))==dec['packet_ids']
    u.connect((dec['packet_ids'][0],0),(dec['decoy_gate'],0))
    assert u.state()==dec['contacted_state']
    count=replay_native(u,dec['native_events'])
    assert count==dec['native_steps']==1
    assert u.state()==dec['final_state'] and dec['pointer_unchanged']
    opposite=c['opposite_symbol']
    u=Universe.from_state(opposite['initial_state'])
    assert pointer(u,root)==opposite['pointer_before']
    other='delta' if seed_symbol=='gamma' else 'gamma'
    assert make_packet(u,other,seed_symbol,canonical_shape(seed_symbol))==opposite['host_packet_ids']
    assert u.state()==opposite['packet_prepared_state']
    u.connect((opposite['host_packet_ids'][0],0),(opposite['host_target_resolution'],0))
    assert u.state()==opposite['contacted_state']
    count+=replay_native(u,opposite['native_events'])
    assert u.state()==opposite['final_state']
    assert pointer(u,root)==opposite['pointer_after']
    assert pointer(u,root)['class']=='principal'
    return count




def replay_binary(w):
    from g045_binary_pointer import packet,read_bit,root_target
    from g016_port import token
    u=Universe.from_state(w['initial_state'])
    root=w['roles']['root'];initial_gates={w['roles'][f'gate_{i}'] for i in range(len(w['input_word'])+1)}
    total=0
    for i,s in enumerate(w['stages']):
        assert u.state()==s['before_state']
        assert s['index']==i and s['host_target_id']==root_target(u,root)
        assert s['host_target_id'] in initial_gates
        reg=w['roles'][f'register_{i}']
        assert s['register_id']==reg
        assert token(u,(reg,1))==s['register_before']
        ids=packet(u,s['payload_symbol'])
        assert ids==s['packet_ids']
        assert u.state()==s['prepared_state']
        assert token(u,(reg,1))==s['register_before']
        root_before=u.wires[(root,1)]
        u.connect((ids[0],0),(s['host_target_id'],0))
        assert u.state()==s['contacted_state']
        assert token(u,(reg,1))==s['register_before']
        assert u.wires[(root,1)]==root_before
        count=replay_native(u,s['native_events'])
        assert count==s['native_rewrites']==3
        assert u.state()==s['after_state']
        assert token(u,(reg,1))==s['register_after']
        assert read_bit(u,reg)==s['code']
        assert list(u.wires[(root,1)])==s['root_after']
        assert root_target(u,root)==w['roles'][f'gate_{i+1}']
        total+=count
    assert w['output_code']==w['input_word']
    assert u.state()==w['final_state']
    assert total==w['native_rewrites']
    return total


def replay_binary_controls(c):
    from g045_binary_pointer import packet
    from g016_port import token
    sham=c['no_contact']
    u=Universe.from_state(sham['before_state'])
    assert packet(u,'gamma')==sham['packet_ids']
    assert u.state()==sham['after_packet_state']
    assert not u.active_pairs()
    decoy=c['disconnected_contact']
    u=Universe.from_state(decoy['before_state'])
    assert u.new_agent('gamma')==decoy['decoy_gate_id']
    assert packet(u,'gamma')==decoy['packet_ids']
    u.connect((decoy['packet_ids'][0],0),(decoy['decoy_gate_id'],0))
    assert u.state()==decoy['contacted_state']
    count=replay_native(u,decoy['native_events'])
    assert count==decoy['native_rewrites']==1
    assert u.state()==decoy['final_state']
    return count+replay_binary(c['counterfactual_G'])+replay_binary(c['counterfactual_D'])


def verify(*,full=False):
    manifest=json.loads((ROOT/'G045_FILE_MANIFEST.json').read_text())
    assert manifest['experiment']=='G-045' and manifest['excluded']=='G045_FILE_MANIFEST.json'
    assert manifest['count']==len(manifest['files'])
    for rel,d in manifest['files'].items():assert sha(ROOT/rel)==d,('G045 integrity',rel)
    inherited=json.loads((ROOT/'G044_FILE_MANIFEST.json').read_text())
    for rel,d in inherited['files'].items():assert sha(ROOT/rel)==d,('Inherited G044 mutated',rel)
    founding=json.loads((ROOT/'SOURCE_INTEGRITY_0_37.json').read_text())
    for rel,d in founding['python_files'].items():assert sha(ROOT/rel)==d,('Founding Python mutated',rel)
    assert len(founding['python_files'])==120
    assert sha(ROOT/'genesis_kernel.py')==KERNEL_SHA
    archive=json.loads((ROOT/'g045_pointer_results.json').read_text())
    assert archive['experiment']=='G-045' and archive['kernel_sha256']==KERNEL_SHA
    total=sum(replay_chain(archive[key]) for key in ('gamma_16','delta_16','gamma_relabel_8'))
    total+=replay_controls(archive['gamma_controls'],'gamma')
    total+=replay_controls(archive['delta_controls'],'delta')
    assert archive['bounded_packet_survey']['count']['designs']==104
    assert archive['bounded_packet_survey']['count']['opposite_principal_lock']==104
    assert archive['bounded_packet_survey']['count'].get('both_handoffs',0)==0
    assert archive['bounded_packet_survey']['count'].get('both_pointer_ready',0)==0
    assert archive['gamma_64_summary']['pointer_handoffs']==64
    assert archive['delta_64_summary']['pointer_handoffs']==64
    assert archive['gamma_64_summary']['native_births']==0
    assert archive['delta_64_summary']['native_births']==0
    assert archive['eight_message_binary_survey']['per_fixed_seed']['gamma']['full_handoff']==1
    assert archive['eight_message_binary_survey']['per_fixed_seed']['delta']['full_handoff']==1
    assert len(archive['local_rule_table'])==48
    binary=json.loads((ROOT/'g045_binary_results.json').read_text())
    assert binary['experiment']=='G-045 binary relay' and binary['kernel_sha256']==KERNEL_SHA
    total+=sum(replay_binary(binary[key]) for key in ('witness','relabel_witness','schedule_witness'))
    total+=replay_binary_controls(binary['controls'])
    assert binary['all_eight_message_words']['histories']==256
    assert binary['all_eight_message_words']['distinct_codes']==256
    assert binary['long_64_summary']['native_rewrites']==192
    assert binary['long_64_summary']['accepted']==64
    assert binary['renaming_and_scheduling']['relabel_checks']==32
    assert binary['renaming_and_scheduling']['scheduling_checks']==12
    assert binary['all_successor_gates_and_registers_host_prebuilt']
    assert binary['each_message_host_produces_packet_and_resolves_current_gate']
    assert binary['native_pointer_handoff_and_per_stage_bit_storage']
    assert not binary['autonomous_fixed_dock']
    assert archive['host_dereferences_pointer_for_each_input']
    assert not archive['fixed_physical_dock_achieved']
    assert not archive['two_symbol_reusable_service_achieved']
    if full:
        assert archive==json.loads(json.dumps(study())),'Independent G-045 unary full recomputation mismatch'
        from g045_binary_pointer import study as binary_study
        assert binary==json.loads(json.dumps(binary_study())),'Independent G-045 binary full recomputation mismatch'
    return {'experiment':'G-045','integrity_files':manifest['count'],
            'inherited_G044_files_unchanged':len(inherited['files']),
            'founding_python_modules_unchanged':len(founding['python_files']),
            'independently_replayed_native_rewrites':total,
            'unary_gamma_handoffs':64,'unary_delta_handoffs':64,
            'binary_depth8_distinct_codes':256,'binary_length64_accepted':64,
            'bounded_binary_packet_designs':104,
            'dual_symbol_direct_anchor_solutions':0,
            'dual_symbol_constant_carrier_success':True,
            'host_routing_eliminated':False,
            'fixed_physical_dock_achieved':False,
            'full_recomputation':full}

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--full',action='store_true')
    a=p.parse_args();print(json.dumps(verify(full=a.full),sort_keys=True,indent=2))
