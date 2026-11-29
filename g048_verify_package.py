"""Independent G-048 verification: file integrity and literal native-only replay.

This verifier reconstructs a closed initial net and applies ONLY the recorded
six founding Universe.rewrite rules. There is no post-initial contact, packet,
service adapter, graph rewiring, or guest-visible scheduling intervention.
"""
from __future__ import annotations
import argparse
import copy
import hashlib
import json
from pathlib import Path
from genesis_kernel import Universe, digest
from g016_port import token
from g048_endogenous import (ROOT,KERNEL_SHA,study,observe,forward_observe,
                             no_source_control,disconnected_control,fuel_control,run_serial,
                             serial_no_source_control,serial_fuel_control)


def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def replay(w):
    u=Universe.from_state(w['initial_state'])
    assert len(u.agents)==w['initial_agents']
    assert len(u.active_pairs())==len(w['initial_word_preencoded_by_host'])
    assert u.next_id==w['initial_next_id']
    roles=w['roles'];word=w['initial_word_preencoded_by_host'];relay=w['relay']
    for i in range(len(word)):
        assert token(u,(roles[f'register_{i}'],1))=={
            'status':'linked','symbol':'gamma','peer_port':1}
    old_ids=set(u.agents)
    new_births=set()
    births_from_sender=set()
    count_by_stage={'sender':0,'receiver':0,'downstream':0}
    delivered=[]
    for event in w['native_events']:
        pair=tuple(event['pair']);assert len(pair)==2
        assert tuple(u.agents[x] for x in pair)==tuple(event['symbols_before'])
        assert pair in u.active_pairs(),('Event not active',pair)
        stage=event['stage']
        assert stage in count_by_stage
        if stage=='sender':
            assert all(x in old_ids for x in pair)
            assert {u.agents[x] for x in pair}=={'gamma','delta'}
        elif stage=='receiver':
            receiver=next((roles[f'receiver_{i}'],i) for i in range(len(word))
                          if roles[f'receiver_{i}'] in pair)
            other=next(x for x in pair if x!=receiver[0])
            assert other in births_from_sender,('Receiver contacted a non-source-born agent',other)
            assert u.agents[other]=={'G':'gamma','D':'delta'}[word[receiver[1]]]
            delivered.append((receiver[1],other))
        else:
            assert relay
            assert any(roles[f'downstream_{i}'] in pair and word[i]=='D' for i in range(len(word)))
            assert any(x in new_births for x in pair)
        first=u.next_id
        assert u.rewrite(*pair)==event['native_rule']
        ids=set(range(first,u.next_id))
        assert sorted(ids)==event['new_ids']
        new_births.update(ids)
        if stage=='sender':births_from_sender.update(ids)
        count_by_stage[stage]+=1
        assert digest(u.state())==event['after_sha256'],('Native event tampered',pair)
    assert not u.active_pairs()
    assert len(delivered)==len(word)
    assert len(set(i for i,_ in delivered))==len(word)
    assert count_by_stage['sender']==len(word)
    assert count_by_stage['receiver']==len(word)
    assert count_by_stage['downstream']==(word.count('D') if relay else 0)
    assert len(w['native_events'])==w['native_rewrites']
    assert len(new_births)==w['born_agents']
    assert ''.join(observe(u,roles[f'register_{i}']) for i in range(len(word)))==word
    if relay:
        for i,bit in enumerate(word):
            assert forward_observe(u,roles[f'downstream_register_{i}'])==('D' if bit=='D' else 'idle')
    assert u.state()==w['final_state']
    assert digest(u.state())==w['final_state_sha256']
    assert u.tick==w['native_rewrites']
    assert u.fuel==w['remaining_fuel']
    return len(w['native_events'])


def replay_serial(w):
    u=Universe.from_state(w['initial_state'])
    roles=w['roles'];depth=w['depth'];bit=w['first_bit_preencoded_by_host']
    assert len(u.agents)==w['initial_agents']==3*depth+1
    assert len(u.active_pairs())==1
    original=set(u.agents)
    born=set()
    receiver_events=set();relay_events=set()
    for event in w['events']:
        pair=tuple(event['pair'])
        assert u.active_pairs()==[pair],('Expected one internally active pair',pair)
        assert tuple(u.agents[v] for v in pair)==tuple(event['symbols_before'])
        for i in range(depth):
            if roles[f'receiver_{i}'] in pair:
                others=[x for x in pair if x!=roles[f'receiver_{i}']]
                assert len(others)==1 and others[0] in born,('Non-native receiver carrier',i)
                receiver_events.add(i)
            if i>0 and roles[f'relay_{i}'] in pair:
                others=[x for x in pair if x!=roles[f'relay_{i}']]
                assert len(others)==1 and others[0] in born,('Non-native relay carrier',i)
                relay_events.add(i)
        first=u.next_id
        assert u.rewrite(*pair)==event['rule']
        ids=set(range(first,u.next_id))
        assert sorted(ids)==event['native_births']
        born|=ids
        assert digest(u.state())==event['after_sha256']
    assert not u.active_pairs()
    assert receiver_events==(set(range(depth)) if bit=='D' else {0})
    assert relay_events==(set(range(1,depth)) if bit=='D' else set())
    assert ''.join(observe(u,roles[f'register_{i}']) for i in range(depth))==w['observations']
    assert u.state()==w['final_state']
    assert digest(u.state())==w['final_state_sha256']
    assert u.tick==w['native_rewrites']
    assert u.next_id-max(original)-1==w['native_births']
    assert u.fuel==w['remaining_fuel']
    return len(w['events'])


def verify(full=False):
    manifest=json.loads((ROOT/'G048_FILE_MANIFEST.json').read_text())
    assert manifest['experiment']=='G-048'
    assert manifest['excluded']=='G048_FILE_MANIFEST.json'
    assert manifest['count']==len(manifest['files'])
    for rel,expected in manifest['files'].items():
        assert sha(ROOT/rel)==expected,('G048 file hash mismatch',rel)
    inherited=json.loads((ROOT/'G047_FILE_MANIFEST.json').read_text())
    assert len(inherited['files'])==476
    for rel,expected in inherited['files'].items():
        assert sha(ROOT/rel)==expected,('G047 inherited hash mismatch',rel)
    founding=json.loads((ROOT/'SOURCE_INTEGRITY_0_37.json').read_text())
    assert len(founding['python_files'])==120
    for rel,expected in founding['python_files'].items():
        assert sha(ROOT/rel)==expected,('Founding module modified',rel)
    assert sha(ROOT/'genesis_kernel.py')==KERNEL_SHA
    data=json.loads((ROOT/'g048_endogenous_results.json').read_text())
    assert data['kernel_sha256']==KERNEL_SHA
    assert data['exhaustive_eight']['distinct_terminal_readouts']==256
    assert data['exhaustive_eight_with_conditional_forwarding']['distinct_terminal_readouts']==256
    assert data['long_closed_net']['recorded_word']=='GD'*32
    assert data['serial_64D']['observations']=='D'*64
    assert data['serial_64D']['native_rewrites']==128
    assert data['serial_64G']['observations']=='G'+'?'*63
    assert data['serial_64G']['native_rewrites']==2
    assert data['no_source_control']==no_source_control()
    assert data['disconnected_control']==disconnected_control()
    assert data['fuel_control']==fuel_control()
    assert data['serial_no_source']==serial_no_source_control()
    assert data['serial_fuel_control']==serial_fuel_control()
    count=sum(replay(w) for w in data['witnesses'].values())
    count_serial=sum(replay_serial(w) for w in data['serial_witnesses'].values())
    assert count==sum(len(w['native_events']) for w in data['witnesses'].values())
    assert count_serial==148
    assert data['preencoded_finite_message_information']
    assert not data['spontaneous_unbounded_communication_proven']
    if full:
        assert json.loads(json.dumps(study()))==data,'Independent recomputation mismatch'
    return {'release':'G-048','manifest_files':manifest['count'],
            'inherited_G047_files_unchanged':len(inherited['files']),
            'founding_python_modules_unchanged':len(founding['python_files']),
            'native_rewrites_replayed_without_host_contacts':count+count_serial,
            'parallel_native_rewrites_replayed':count,
            'serial_native_rewrites_replayed':count_serial,
            'eight_symbol_histories_recomputed':256 if full else None,
            'finite_internal_delivery_demonstrated':True,
            'unbounded_spontaneous_communication_demonstrated':False,
            'full_recomputation':full}

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--full',action='store_true');args=p.parse_args()
    print(json.dumps(verify(args.full),indent=2,sort_keys=True))
