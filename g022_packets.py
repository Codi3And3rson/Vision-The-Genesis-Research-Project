"""G-022: isolated, loop-bearing symbol packets gate prebuilt annihilation ladders.

IMPORTANT: This is a finite *addressed, matched-symbol* transducer, NOT a
single reusable input socket or arbitrary word communication. One externally
prepared one-agent packet is attached to each pre-existing addressed gate;
all internal principal-principal joins are caused by *native* rewrites.
The original genesis_kernel.Universe.rewrite is used without modification.
"""
from __future__ import annotations

import argparse
import json
import random
from pathlib import Path

from genesis_kernel import Universe, digest
from g016_port import token
from g019_invariants import port_class
from g021_cascades import make_ladder

ROOT = Path(__file__).resolve().parent
SYMBOLS = ('gamma', 'delta', 'epsilon')


def gate_symbols(count: int, pattern: str='alternating', first_symbol: str='gamma') -> list[str]:
    if count < 1 or pattern not in ('alternating','uniform') or first_symbol not in ('gamma','delta'):
        raise ValueError('Invalid construction')
    return [first_symbol if pattern == 'uniform' or i % 2 == 0
            else ('delta' if first_symbol == 'gamma' else 'gamma') for i in range(count)]


def build(stages=8, pattern='alternating', first_symbol='gamma'):
    """Return quiescent circuit and roles; only receiver-port observations matter.

    Every dormant internal principal pair connects to the *auxiliary* ports of
    a dedicated gate; external inputs may touch only that gate's free
    principal, never the internal pair's principal ports.
    """
    symbols=gate_symbols(stages,pattern,first_symbol)
    w,r,pairs,t=make_ladder(stages,mode='contact',first_symbol=first_symbol)
    w.capacity=max(512,4*stages+32)
    w.fuel=max(512,8*stages+32)
    gates=[]
    for (a,b),s in zip(pairs,symbols):
        g=w.new_agent(s)
        w.connect((g,1),(a,0))
        w.connect((g,2),(b,0))
        gates.append(g)
    w.validate()
    assert not w.active_pairs()
    return w,r,pairs,t,gates,symbols


def relabel(w,r,pairs,t,gates,seed):
    rng=random.Random(seed)
    old=sorted(w.agents)
    new=old[:];rng.shuffle(new)
    mapping=dict(zip(old,new))
    v=Universe(capacity=w.capacity,fuel=w.fuel,next_id=w.next_id,tick=w.tick)
    v.agents={mapping[n]:s for n,s in w.agents.items()}
    for a,b in w.wires.items():
        if a<b:v.connect((mapping[a[0]],a[1]),(mapping[b[0]],b[1]))
    v.validate()
    return v,mapping[r],[(mapping[a],mapping[b]) for a,b in pairs],mapping[t],[mapping[g] for g in gates]


def inject(w: Universe, gate: int, symbol: str, *, loop=True):
    if symbol not in SYMBOLS or (symbol=='epsilon' and loop):
        raise ValueError('Only gamma/delta allow an auxiliary loop')
    if (gate,0) in w.wires:
        raise ValueError('Gate already occupied')
    packet=w.new_agent(symbol)
    if loop:
        w.connect((packet,1),(packet,2))
    w.connect((packet,0),(gate,0))
    w.validate()
    return packet


def drain(w: Universe, *, scheduler='min', scheduler_seed=0, horizon=48, on_rewrite=None):
    if scheduler not in ('min','max','random'):
        raise ValueError('Invalid scheduler')
    rng=random.Random(scheduler_seed)
    rewrites=[]
    for _ in range(horizon):
        active=w.active_pairs()
        if not active:break
        pair=active[0] if scheduler=='min' else active[-1] if scheduler=='max' else rng.choice(active)
        rule=w.rewrite(*pair)
        rewrites.append(rule)
        if on_rewrite is not None:on_rewrite(list(pair),rule)
    else:
        raise RuntimeError('Horizon exhausted: not an accepted quiescent result')
    return rewrites


def run(stages=8, *, rounds=7, pattern='alternating',first_symbol='gamma',
        relabel_seed=None,scheduler='min',scheduler_seed=29,history=False):
    if rounds<1 or rounds>stages:raise ValueError('Number of messages must be 1..stages')
    w,r,p,t,gates,types=build(stages,pattern,first_symbol)
    if relabel_seed is not None:
        w,r,p,t,gates=relabel(w,r,p,t,gates,relabel_seed)
    initial=w.state();events=[];rows=[]
    previous=digest({'g022':'initial','state_hash':digest(initial)})
    def event(kind,**kwargs):
        nonlocal previous
        payload={'kind':kind,**kwargs,'state_hash':digest(w.state()),'previous_event_hash':previous}
        payload['event_hash']=digest({'previous_event_hash':previous,
                                      'payload':{k:v for k,v in payload.items() if k not in ('previous_event_hash','event_hash')}})
        previous=payload['event_hash']
        if history:events.append(payload)

    for i in range(rounds):
        assert w.active_pairs()==[]
        before=token(w,(r,1))
        assert port_class(w,r,1)=='mutable_auxiliary'
        packet=inject(w,gates[i],types[i],loop=True)
        assert token(w,(r,1))==before,'Lab packet attachment directly modified output'
        event('external_packet',round=i+1,gate=gates[i],node=packet,symbol=types[i],loop=True)
        def recorder(pair,rule):event('native_rewrite',round=i+1,pair=pair,rule=rule)
        rules=drain(w,scheduler=scheduler,scheduler_seed=scheduler_seed+i,horizon=24,on_rewrite=recorder)
        after=token(w,(r,1))
        stage_type=first_symbol if i%2==0 else ('delta' if first_symbol=='gamma' else 'gamma')
        assert rules==[types[i]+'-'+types[i],stage_type+'-'+stage_type],(i,rules)
        assert r in w.agents and after!=before and port_class(w,r,1)=='mutable_auxiliary'
        assert not w.active_pairs()
        rows.append({'round':i+1,'packet_symbol':types[i], 'gate':gates[i], 'packet':packet,
                     'rules':rules,'before':before,'after':after,
                     'receiver_survives':True,'receiver_mutable':True,
                     'state_hash':digest(w.state()),'remaining_agents':len(w.agents)})
    outcome={'stages':stages,'rounds':rounds,'pattern':pattern,'first_symbol':first_symbol,
             'scheduler':scheduler,'receiver':r,'gates':gates,'packet_symbols':types[:rounds],
             'native_rewrites':sum(len(x['rules']) for x in rows),
             'external_packets':rounds, 'externally_joined_internal_pairs':0,
             'receiver_changes':sum(x['before']!=x['after'] for x in rows),
             'receiver_mutable':port_class(w,r,1)=='mutable_auxiliary',
             'future_gate_ready':rounds<stages and (gates[rounds],0) not in w.wires,
             'final_agents':len(w.agents),'initial_hash':digest(initial),
             'final_hash':digest(w.state()),'rows':rows}
    if history:
        outcome.update({'initial_state':initial,'final_state':w.state(),
                        'events':events,'last_event_hash':previous,
                        'stage_pairs':[list(x) for x in p]})
    return outcome


def counterfactual_controls(stages=8,pattern='alternating',first_symbol='gamma',rounds=7):
    w,r,p,t,gates,types=build(stages,pattern,first_symbol)
    checks=[]
    for i in range(rounds):
        initial_token=token(w,(r,1))
        base=w.state()
        arms={}
        for symbol in SYMBOLS:
            q=Universe.from_state(base)
            packet=inject(q,gates[i],symbol,loop=(symbol!='epsilon'))
            before=token(q,(r,1))
            rules=drain(q,horizon=36)
            arms[symbol]={'changed':token(q,(r,1))!=initial_token,
                          'after':token(q,(r,1)),
                          'rules':rules,'mutable':port_class(q,r,1)=='mutable_auxiliary',
                          'packet_consumed':packet not in q.agents}
            assert before==initial_token
        bare=Universe.from_state(base)
        inject(bare,gates[i],types[i],loop=False)
        bare_rules=drain(bare,horizon=36)
        no_input=Universe.from_state(base)
        assert not no_input.active_pairs()
        assert token(no_input,(r,1))==initial_token
        controls={'round':i+1,'expected_symbol':types[i],
                  'alternatives':arms,
                  'bare_same_symbol':{'after':token(bare,(r,1)),'rules':bare_rules},
                  'no_input':{'after':initial_token,'rules':[]}}
        expected=arms[types[i]]
        assert expected['changed'] and expected['mutable']
        assert all(arms[sym]['after']!=expected['after'] for sym in SYMBOLS if sym!=types[i])
        assert controls['bare_same_symbol']['after']==initial_token
        checks.append(controls)
        inject(w,gates[i],types[i],loop=True)
        native=drain(w)
        assert len(native)==2 and token(w,(r,1))==expected['after']
    return {'stages':stages,'rounds':rounds,'controls':checks,'all_pass':True}


def missing_loop_control():
    w,r,p,t,gates,types=build(8)
    before=token(w,(r,1))
    inject(w,gates[0],types[0],loop=False)
    rules=drain(w)
    return {'native_rules':rules,'receiver_unchanged':token(w,(r,1))==before,
            'remaining_active':len(w.active_pairs()),'receiver_mutable':port_class(w,r,1)=='mutable_auxiliary'}


def wrong_socket_control():
    w,r,p,t,gates,types=build(8)
    before=token(w,(r,1))
    inject(w,gates[1],types[1],loop=True)
    rules=drain(w)
    return {'native_rules':rules,'receiver_unchanged':token(w,(r,1))==before,
            'receiver_mutable':port_class(w,r,1)=='mutable_auxiliary'}



def missing_gate_wire_control():
    w,r,p,t,gates,types=build(8)
    before=token(w,(r,1))
    endpoint=(gates[0],1)
    other=w.wires.pop(endpoint)
    assert other==(p[0][0],0)
    assert w.wires.pop(other)==endpoint
    w.validate()
    inject(w,gates[0],types[0],loop=True)
    rules=drain(w)
    return {'native_rules':rules,'receiver_unchanged':token(w,(r,1))==before,
            'remaining_active':len(w.active_pairs())}

def experiment():
    configurations=[]
    for n in (7,8,12,32,64,96):
        for pattern in ('uniform','alternating'):
            for initial in ('gamma','delta'):
                result=run(n,rounds=n,pattern=pattern,first_symbol=initial)
                configurations.append({'stages':n,'pattern':pattern,'first_symbol':initial,
                    'receiver_changes':result['receiver_changes'],
                    'native_rewrites':result['native_rewrites'],
                    'remaining_mutable':result['receiver_mutable'],
                    'final_agents':result['final_agents']})
    controls=[counterfactual_controls(stages=8,pattern='alternating',first_symbol=c)
              for c in ('gamma','delta')]
    relabels=[]
    for n,pattern,initial in ((8,'alternating','gamma'),(8,'alternating','delta'),(12,'uniform','gamma'),(12,'uniform','delta')):
        base=run(n,rounds=n-1 if n==8 else n,pattern=pattern,first_symbol=initial)
        good=0
        for seed in range(64):
            test=run(n,rounds=n-1 if n==8 else n,pattern=pattern,first_symbol=initial,relabel_seed=seed)
            if [(row['packet_symbol'],row['rules'],row['after']) for row in test['rows']]==\
               [(row['packet_symbol'],row['rules'],row['after']) for row in base['rows']]:good+=1
        relabels.append({'stages':n,'pattern':pattern,'first_symbol':initial,'passed':good,'attempted':64})
    scheduling=[]
    base=run(12,rounds=11)
    for sched in ('min','max','random'):
        for seed in range(16):
            trial=run(12,rounds=11,scheduler=sched,scheduler_seed=seed)
            scheduling.append({'scheduler':sched,'seed':seed,'passed':
                [row['after'] for row in trial['rows']]==[row['after'] for row in base['rows']]})
    return {'experiment':'G-022','architecture':'addressed one-agent loop packet gates',
            'constructed':configurations,'counterfactuals':controls,
            'relabel':relabels,'scheduling':{'attempted':len(scheduling),'passed':sum(x['passed'] for x in scheduling)},
            'controls':{'bare_input':missing_loop_control(),'wrong_socket':wrong_socket_control(),
                        'missing_gate_wire':missing_gate_wire_control()},
            'limits':['preconstructed finite stages','externally addressed per-round socket',
                     'loop-bearing packet preassembled externally','predeclared matching packet sequence',
                     'no autonomous source or indefinite renewal']}


def make_archive():
    cases=[(8,7,'alternating','gamma'),(8,7,'alternating','delta'),
           (12,12,'uniform','gamma'),(12,12,'uniform','delta')]
    return {'experiment':'G-022','histories':[run(n,rounds=k,pattern=pt,first_symbol=s,history=True)
                                              for n,k,pt,s in cases]}


def replay(trace):
    w=Universe.from_state(trace['initial_state'])
    previous=digest({'g022':'initial','state_hash':digest(w.state())})
    counts={'external_packet':0,'native_rewrite':0}
    for e in trace['events']:
        assert e['previous_event_hash']==previous
        assert e['event_hash']==digest({'previous_event_hash':previous,
            'payload':{k:v for k,v in e.items() if k not in ('previous_event_hash','event_hash')}})
        if e['kind']=='external_packet':
            assert not w.active_pairs()
            node=inject(w,e['gate'],e['symbol'],loop=e['loop'])
            assert node==e['node']
        elif e['kind']=='native_rewrite':
            a,b=e['pair']
            assert w.wires.get((a,0))==(b,0)
            assert w.rewrite(a,b)==e['rule']
        else:raise AssertionError('Unknown action')
        counts[e['kind']]+=1
        assert digest(w.state())==e['state_hash']
        previous=e['event_hash']
    assert previous==trace['last_event_hash']
    assert digest(w.state())==trace['final_hash']
    assert w.state()==trace['final_state']
    assert counts['native_rewrite']==2*trace['rounds']
    assert counts['external_packet']==trace['rounds']
    assert port_class(w,trace['receiver'],1)=='mutable_auxiliary'
    return {'verified':True,'counts':counts,'events':len(trace['events']),'final_hash':digest(w.state())}


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('action',choices=('experiment','archive','verify','sample'))
    ap.add_argument('--out',type=Path)
    args=ap.parse_args()
    if args.action=='experiment':data=experiment()
    elif args.action=='archive':data=make_archive()
    elif args.action=='verify':
        archive=json.loads((args.out or ROOT/'g022_archive.json').read_text())
        data=[replay(h) for h in archive['histories']]
    else:data=run(8,rounds=7,history=True)
    print(json.dumps(data if args.action=='verify' else {'action':args.action,'verified_output':True},indent=2))
    if args.out and args.action!='verify':args.out.write_text(json.dumps(data,sort_keys=True,indent=2)+'\n')


if __name__=='__main__':main()
