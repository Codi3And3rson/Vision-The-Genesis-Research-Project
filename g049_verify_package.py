"""Independent file/hash, local-causality, and exact-native-event G-049 verifier."""
from __future__ import annotations
import argparse
import copy
import hashlib
import json
from pathlib import Path
from genesis_kernel import Universe, digest
from g016_port import token
from g049_endogenous import ROOT,KERNEL_SHA,EDGES,BIT_SYMBOL,INVERSE,experiment,INITIAL_READOUT


def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def replay(w):
    assert w['first_input'] in ('G','D')
    bit=w['first_input']
    u=Universe.from_state(w['initial_state'])
    assert w['initial_agent_count']==len(u.agents)==6
    assert w['initial_observation']==token(u,(w['register_role_agent'],1))==INITIAL_READOUT
    source=set(w['source_pair']); assert len(source)==2
    assert len(u.active_pairs())==1 and set(u.active_pairs()[0])==source
    original=set(u.agents)
    born_at={};events=w['events'];parents={tuple(u.active_pairs()[0]):None}
    assert len(events)==w['native_rewrites']
    receiver_events=[]
    prev_hash=digest(u.state())
    for i,e in enumerate(events):
        assert i==e['event']
        pair=tuple(e['pair']);assert pair in u.active_pairs()
        assert [u.agents[x] for x in pair]==e['symbols_before']
        assert e['before_sha256']==prev_hash
        assert e['activation_parent']==parents[pair]
        if i==0:assert set(pair)==source
        else:
            parent=parents[pair]
            assert isinstance(parent,int) and 0<=parent<i
            chain=parent
            while chain!=0:
                ancestor=events[chain]['activation_parent']
                assert isinstance(ancestor,int) and 0<=ancestor<chain
                chain=ancestor
        if w['receiver_role_agent'] in pair:
            other=next(x for x in pair if x!=w['receiver_role_agent'])
            assert other not in original
            assert other in born_at and born_at[other]<i
            assert u.agents[other]==BIT_SYMBOL[INVERSE[bit]]
            receiver_events.append({'event':i,'symbol':u.agents[other],
                                    'native_born':True,'carrier_id':other,
                                    'birth_event':born_at[other],
                                    'activation_parent':parents[pair]})
        first=u.next_id
        assert u.rewrite(*pair)==e['rule']
        created=list(range(first,u.next_id))
        assert created==e['born_ids']
        born_at.update({node:i for node in created})
        # Reconstruct pair activation using surviving parents and the event's
        # own declared newly active pairs, checking actual current actives.
        fresh=[p for p in u.active_pairs() if p not in parents]
        assert [list(x) for x in fresh]==e['new_active_pairs']
        for p in fresh:parents[p]=i
        prev_hash=digest(u.state());assert prev_hash==e['after_sha256']
    assert not u.active_pairs()
    assert len(receiver_events)==1
    assert receiver_events==w['receiver_events']
    assert u.tick==w['native_rewrites']
    assert u.fuel==w['fuel_remaining']
    assert u.next_id-7==w['native_births']
    assert len(u.agents)==w['terminal_agent_count']
    assert w['terminal_observation']==token(u,(w['register_role_agent'],1))
    assert w['terminal_observation']=={'status':'linked','symbol':BIT_SYMBOL[INVERSE[bit]],'peer_port':0}
    assert w['terminal_bit']==INVERSE[bit]
    assert w['computed_second_message']==INVERSE[bit]
    assert digest(u.state())==w['final_sha256']
    assert u.state()==w['final_state']
    assert w['initial_fuel']==u.fuel+u.tick
    return len(events)


def verify(full=False):
    manifest=json.loads((ROOT/'G049_FILE_MANIFEST.json').read_text())
    assert manifest['release']=='G-049'
    assert manifest['excluded']=='G049_FILE_MANIFEST.json'
    assert manifest['count']==len(manifest['files'])
    for name,expected in manifest['files'].items():
        assert sha(ROOT/name)==expected,('G049 file hash mismatch',name)
    inherited=json.loads((ROOT/'G048_FILE_MANIFEST.json').read_text())
    assert len(inherited['files'])==495
    for name,expected in inherited['files'].items():
        assert sha(ROOT/name)==expected,('G048 inherited hash mismatch',name)
    founding=json.loads((ROOT/'SOURCE_INTEGRITY_0_37.json').read_text())
    assert len(founding['python_files'])==120
    for name,expected in founding['python_files'].items():
        assert sha(ROOT/name)==expected,('Founding module modified',name)
    assert sha(ROOT/'genesis_kernel.py')==KERNEL_SHA
    d=json.loads((ROOT/'g049_results.json').read_text())
    assert d['kernel_sha256']==KERNEL_SHA
    assert d['initial_agent_count']==6 and d['sole_input_variation']=='symbol of original agent 2'
    assert d['terminal_map']=={'G':'D','D':'G'}
    assert d['initial_observation_identical']
    assert d['helper_full_inversion_count']==1
    assert d['runtime_host_packet_allocation']==0
    assert d['runtime_host_connect_or_retarget']==0
    assert d['strict_native_only']
    assert not d['independent_new_entropy_demonstrated']
    assert not d['self_sustaining_communication_demonstrated']
    a,b=d['witnesses']['G'],d['witnesses']['D']
    ga=a['initial_state'];da=b['initial_state'];assert ga['wires']==da['wires']
    assert len(ga['agents'])==len(da['agents'])==6
    assert [x for x in ga['agents'] if x!=da['agents'][ga['agents'].index(x)]]==[[2,'gamma']]
    assert ga['agents'][1]==[2,'gamma'] and da['agents'][1]==[2,'delta']
    assert ga['fuel']==da['fuel'] and ga['capacity']==da['capacity']
    total=replay(a)+replay(b)
    assert total==d['total_archived_native_rewrites']==10
    controls=d['controls']
    for bit in 'GD':
        off=controls['source_disabled'][bit]
        assert off['initial_active_pairs']==0 and off['native_rewrites']==0
        assert off['terminal_readout']==off['initial_readout']==INITIAL_READOUT
        cut=controls['receiver_cut'][bit]
        assert cut['computed_second_message']=='?'
        assert cut['terminal_readout']==INITIAL_READOUT
    if full:
        assert json.loads(json.dumps(experiment()))==d,'G049 full recomputation disagrees'
    return {'release':'G-049','manifest_files':len(manifest['files']),
            'inherited_G048_files_unchanged':len(inherited['files']),
            'founding_python_modules_unchanged':len(founding['python_files']),
            'native_rewrites_independently_replayed':total,
            'fixed_wiring_counterfactual_confirmed':True,
            'computed_binary_inversion_confirmed':True,
            'full_recomputation':full,
            'unbounded_autonomous_communication_demonstrated':False}

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--full',action='store_true');args=p.parse_args()
    print(json.dumps(verify(full=args.full),indent=2,sort_keys=True))
