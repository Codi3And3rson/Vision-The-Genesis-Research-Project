"""G-037: selected-successor to native terminal decoder coupling.

The founding six rules live exclusively in inherited genesis_kernel.py.
All construction, symbol injection, first/second contact, controlled cuts,
and the idealized shared-dock assumption are HOST OPERATIONS, not native rules.
The second packet is a fixed three-agent geometry with its first symbol
variable, *independent of the preceding input bit*; no host bit-routing.

A successful two-symbol TERMINAL discrimination does not demonstrate an
ongoing two-symbol decoder: two arms end with locked output connections and
none exposes a renewed third gate. Non-autonomous finite prebuilt circuit.
"""
from __future__ import annotations
import argparse
import hashlib
import itertools
import json
import random
from collections import Counter
from pathlib import Path
from genesis_kernel import Universe,digest
from g016_port import token
from g019_invariants import port_class
from g025_codec import pairings
from g036_selector import build as base_build, relabel, available, status, drain

ROOT=Path(__file__).resolve().parent
SYMS=('gamma','delta')
# Both relay connections are externally constructed *before* either input.
RELAY=(('primary',1,14,2),('alternate',2,17,2))
PACKET_HELPER='gamma'
PACKET_NEUTRAL='delta'
PACKET_SHAPE=((1,5),(3,6),(4,7))
KERNEL_SHA='67ae1afcbac32ca8d6422c95c331dfda5bba367cda8d6d4cfd2b85b9cec1ace2'


def build(relay=RELAY):
    w,r=base_build()
    if w.active_pairs() or available(w,r):raise AssertionError('initial selector not dormant')
    for gate,port,n,aux in relay:
        if gate not in ('primary','alternate'):raise ValueError(gate)
        w.connect((r[gate],port),(n,aux))
    w.validate()
    assert not w.active_pairs() and not available(w,r)
    return w,r


def first(bit, *, relay=RELAY, scheduler='min',seed=0,relabel_seed=None, trace=False):
    if bit not in SYMS:raise ValueError(bit)
    w,r=build(relay)
    if relabel_seed is not None:w,r=relabel(w,r,relabel_seed)
    initial=w.state()
    # Externally set the prebuilt payload symbol and attach the first carrier.
    w.agents[r['payload']]=bit;w.validate();prepared=w.state()
    w.connect((r['input_carrier'],0),(r['head'],0));contacted=w.state()
    events=drain(w,scheduler=scheduler,seed=seed,trace=trace,roles=r,horizon=100)
    recv=r['receiver'];out=token(w,(recv,2)) if recv in w.agents else None
    docks=available(w,r)
    result={'input':bit,'roles':r,'receiver_survives':recv in w.agents,
            'readout':out,'mutable':recv in w.agents and port_class(w,recv,2)=='mutable_auxiliary',
            'dock':docks,'status':status(w,r),'quiescent':not w.active_pairs(),
            'native_rewrites':w.tick-contacted['tick'],'state_hash':digest(w.state()),
            'host_first_payload_assignment':True,'host_first_contact':True}
    if trace:result.update(initial_state=initial,prepared_state=prepared,
                           contacted_state=contacted,final_state=w.state(),events=events)
    return result


def contact_second(w,r,bit, *,helper=PACKET_HELPER,neutral=PACKET_NEUTRAL,shape=PACKET_SHAPE):
    """Host creates same shape for both bits and contacts only free dock gate."""
    if bit not in SYMS:raise ValueError(bit)
    slots=available(w,r)
    if len(slots)!=1 or w.active_pairs():raise ValueError('No unique quiescent dock')
    before=token(w,(r['receiver'],2))
    p,h,n=(w.new_agent(sym) for sym in (bit,helper,neutral))
    ports=((p,1),(p,2),(h,0),(h,1),(h,2),(n,0),(n,1),(n,2))
    for a,b in shape:w.connect(ports[a],ports[b])
    if w.active_pairs():raise ValueError('Packet active before contact')
    w.connect((p,0),(r[slots[0]],0))
    w.validate()
    if token(w,(r['receiver'],2))!=before:raise AssertionError('Host contact directly altered readout')
    return {'slot':slots[0],'agent_ids':[p,h,n],'shape':[list(pair) for pair in shape],
            'host_packet_created':True,'host_contact_created':True}


def second(a,b, *,relay=RELAY,helper=PACKET_HELPER,neutral=PACKET_NEUTRAL,shape=PACKET_SHAPE,
           scheduler='min',seed=0,relabel_seed=None,trace=False):
    f=first(a,relay=relay,scheduler=scheduler,seed=seed,relabel_seed=relabel_seed,trace=True)
    w=Universe.from_state(f['final_state']);r=f['roles'];before=token(w,(r['receiver'],2))
    contact=contact_second(w,r,b,helper=helper,neutral=neutral,shape=shape)
    contacted=w.state()
    events=drain(w,scheduler=scheduler,seed=seed+100000,trace=trace,roles=r,horizon=120)
    after=token(w,(r['receiver'],2)) if r['receiver'] in w.agents else None
    mut=r['receiver'] in w.agents and port_class(w,r['receiver'],2)=='mutable_auxiliary'
    result={'word':a+b,'first_input':a,'second_input':b,'first_readout':before,
            'second_readout':after,'second_changed':after!=before,
            'receiver_survives':r['receiver'] in w.agents,'receiver_mutable':mut,
            'receiver_port_class':port_class(w,r['receiver'],2) if r['receiver'] in w.agents else 'consumed',
            'second_contact':contact,'selected_slot':contact['slot'],
            'remaining_available':available(w,r),'quiescent':not w.active_pairs(),
            'native_rewrites_first':f['native_rewrites'],
            'native_rewrites_second':w.tick-contacted['tick'],'final_hash':digest(w.state())}
    if trace:result.update(first_history=f,second_contacted_state=contacted,
                           final_state=w.state(),second_events=events)
    return result


def truth(*,relay=RELAY,helper=PACKET_HELPER,neutral=PACKET_NEUTRAL,shape=PACKET_SHAPE,
          scheduler='min',seed=0,relabel_seed=None,trace=False):
    rows={a+b:second(a,b,relay=relay,helper=helper,neutral=neutral,shape=shape,
                     scheduler=scheduler,seed=seed,relabel_seed=relabel_seed,trace=trace)
          for a,b in itertools.product(SYMS,repeat=2)}
    tokenid=lambda x:json.dumps(x,sort_keys=True)
    outputs=[tokenid(row['second_readout']) for row in rows.values()]
    second_distinct=all(tokenid(rows[a+'gamma']['second_readout'])!=tokenid(rows[a+'delta']['second_readout']) for a in SYMS)
    return {'rows':rows,'four_unique_final_outputs':len(set(outputs))==4,
            'second_bit_distinguished_after_each_first':second_distinct,
            'all_second_changed':all(r['second_changed'] for r in rows.values()),
            'all_receiver_survive':all(r['receiver_survives'] for r in rows.values()),
            'mutable_count':sum(r['receiver_mutable'] for r in rows.values()),
            'third_gate_available_count':sum(bool(r['remaining_available']) for r in rows.values()),
            'fully_reusable_two_message_decoder':False}


def screen(relay=RELAY):
    """A complete finite G-037 packet family, no stochastic sampling.

    764 partial matchings on eight packet ports and 3x3 helper types, excluding
    any matching with an active pair *before* contact. Each packet geometry is
    identical for both message bits; both histories are compared.
    """
    f={a:first(a,relay=relay,trace=True) for a in SYMS}
    states={a:Universe.from_state(f[a]['final_state']) for a in SYMS}
    r=f['gamma']['roles']
    counts=Counter();best=[]
    for helper,neutral in itertools.product(('gamma','delta','epsilon'),repeat=2):
        for shape in pairings(8):
            if (2,5) in shape:continue
            counts['tested_packet_designs']+=1
            arm={}
            for a,b in itertools.product(SYMS,repeat=2):
                w=Universe.from_state(states[a].state())
                try:
                    contact_second(w,r,b,helper=helper,neutral=neutral,shape=shape)
                    drain(w,horizon=120)
                    if r['receiver'] not in w.agents:raise ValueError('receiver consumed')
                    arm[a+b]=(token(w,(r['receiver'],2)),port_class(w,r['receiver'],2))
                except (ValueError,RuntimeError,AssertionError):
                    arm[a+b]=None
            if any(x is None for x in arm.values()):continue
            counts['all_four_valid']+=1
            changed=sum(arm[a+b][0]!=f[a]['readout'] for a,b in itertools.product(SYMS,repeat=2))
            mutable=sum(x[1]=='mutable_auxiliary' for x in arm.values())
            distinct=all(arm[a+'gamma'][0]!=arm[a+'delta'][0] for a in SYMS)
            four_unique=len(set(json.dumps(x[0],sort_keys=True) for x in arm.values()))==4
            counts['changed_'+str(changed)]+=1
            counts['mutable_'+str(mutable)]+=1
            if distinct:counts['second_bit_distinguished']+=1
            if four_unique:counts['four_unique_outputs']+=1
            if distinct and changed==4:counts['four_changed_and_second_distinct']+=1
            if distinct and changed==4 and mutable==4:counts['four_changed_distinct_mutable']+=1
            if four_unique and changed==4 and len(best)<4:
                best.append({'helper':helper,'neutral':neutral,'shape':[list(z) for z in shape],
                             'mutable':mutable,'outputs':{k:v[0] for k,v in arm.items()}})
    return {'relay':[list(x) for x in relay],'counts':dict(counts),'examples':best,
            'scope':'All noninternally active partial-matchings of eight ports in an externally created three-agent packet with two variable-symbol choices, on a prebuilt G-036 selected-successor circuit.'}


def robustness(nrelabel=32,nrandom=16):
    cases=[('min',0,None),('max',0,None)]
    cases += [('random',i,None) for i in range(nrandom)]
    cases += [('min',0,i) for i in range(nrelabel)]
    c=Counter();examples=[]
    for scheduler,seed,label in cases:
        c['paired_conditions']+=1
        t=truth(scheduler=scheduler,seed=seed,relabel_seed=label)
        c['arms']+=4
        if t['four_unique_final_outputs']:c['four_unique']+=1
        if t['all_second_changed']:c['all_second_changed']+=1
        if t['second_bit_distinguished_after_each_first']:c['second_bit_distinguished']+=1
        if t['mutable_count']==4:c['all_mutable']+=1
        if len(examples)<3 and not t['four_unique_final_outputs']:
            examples.append({'scheduler':scheduler,'seed':seed,'relabel':label,
                             'outputs':{k:v['second_readout'] for k,v in t['rows'].items()}})
    return {'counts':dict(c),'random_schedules':nrandom,'relabels':nrelabel,'exceptions':examples}


def control():
    configs={'without_relays':(), 'primary_relay_only':(RELAY[0],),
             'alternate_relay_only':(RELAY[1],),'both_relays':RELAY}
    out={}
    for name,edges in configs.items():
        t=truth(relay=edges)
        out[name]={'outputs':{k:v['second_readout'] for k,v in t['rows'].items()},
                   'changed_count':sum(v['second_changed'] for v in t['rows'].values()),
                   'mutable_count':t['mutable_count'],
                   'four_unique':t['four_unique_final_outputs'],
                   'second_distinct':t['second_bit_distinguished_after_each_first']}
    return out


def report():
    tr=truth(trace=True)
    return {'experiment':'G-037','kernel_sha256':hashlib.sha256((ROOT/'genesis_kernel.py').read_bytes()).hexdigest(),
            'relay':[list(x) for x in RELAY],'packet_helper':PACKET_HELPER,'packet_neutral':PACKET_NEUTRAL,
            'packet_shape':[list(x) for x in PACKET_SHAPE],
            'truth':tr,'causal_controls':control(),'packet_survey':screen(),
            'robustness':robustness(),
            'scope':{'four_terminal_outputs_distinguishable':tr['four_unique_final_outputs'],
                     'fully_reusable_decoder':False,
                     'native_rules_unchanged':True,'externally_preconstructed_relays':True,
                     'packet_creation_and_contact_host_side':True,
                     'future_gate_native_regeneration_demonstrated':False},
            'limitations':[
                'The two relay wires are added by the host before the first input; they are not discovered or grown autonomously.',
                'The host prepares and attaches both packets, using the same predeclared dock, without selecting an internal gate based on a bit.',
                'Four distinguishable final states are TERMINAL readouts, not reusable two-bit memory: two lock the receiver and none releases a third gate.',
                'The packet geometry is externally selected during bounded experimentation but then fixed for all four test words.',
                'Native rewrites are solely genesis_kernel.Universe.rewrite; the experiment has finite prebuilt substrate.',
                'Finite computational discrimination is not evidence of life, intelligence or independent continuation.'
            ]}


def replay(row):
    f=row['first_history'];r=f['roles'];w=Universe.from_state(f['initial_state'])
    w.agents[r['payload']]=f['input'];w.validate();assert w.state()==f['prepared_state']
    w.connect((r['input_carrier'],0),(r['head'],0));assert w.state()==f['contacted_state']
    n=0
    for e in f['events']:
        assert list(e['pair']) in [list(x) for x in w.active_pairs()]
        assert w.rewrite(*e['pair'])==e['rule']
        assert digest(w.state())==e['hash'];n+=1
    assert w.state()==f['final_state']
    p=row['second_contact'];ids=p['agent_ids'];bit=row['second_input']
    assert [w.new_agent(sym) for sym in (bit,PACKET_HELPER,PACKET_NEUTRAL)]==ids
    ports=((ids[0],1),(ids[0],2),(ids[1],0),(ids[1],1),(ids[1],2),(ids[2],0),(ids[2],1),(ids[2],2))
    for a,b in p['shape']:w.connect(ports[a],ports[b])
    assert available(w,r)==[p['slot']]
    w.connect((ids[0],0),(r[p['slot']],0))
    assert w.state()==row['second_contacted_state']
    for e in row['second_events']:
        assert list(e['pair']) in [list(x) for x in w.active_pairs()]
        assert w.rewrite(*e['pair'])==e['rule']
        assert digest(w.state())==e['hash'];n+=1
    assert w.state()==row['final_state']
    assert digest(w.state())==row['final_hash']
    return n


def verify(path,full=False):
    x=json.loads(Path(path).read_text())
    assert x['experiment']=='G-037' and x['kernel_sha256']==KERNEL_SHA
    assert x['truth']['four_unique_final_outputs'] and x['truth']['all_second_changed']
    assert x['truth']['mutable_count']<4
    n=sum(replay(r) for r in x['truth']['rows'].values())
    res={'histories_replayed':4,'native_rewrites_replayed':n}
    if full:
        assert json.loads(json.dumps(report()))==x
        res['independently_recomputed']=True
    return res


def main():
    p=argparse.ArgumentParser();p.add_argument('command',choices=('generate','verify'))
    p.add_argument('--report',default='g037_results.json');p.add_argument('--full',action='store_true')
    a=p.parse_args();path=ROOT/a.report
    if a.command=='generate':
        x=report();path.write_text(json.dumps(x,indent=2,sort_keys=True)+'\n')
        print(json.dumps({'truth':{k:{'after':v['second_readout'],'mutable':v['receiver_mutable']} for k,v in x['truth']['rows'].items()},
                          'packet_survey':x['packet_survey']['counts'],'robustness':x['robustness']['counts']},indent=2))
    else:print(json.dumps(verify(path,a.full),indent=2))
if __name__=='__main__':main()
