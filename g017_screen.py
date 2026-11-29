"""Independent G-017 search for multi-event fixed-port readouts in random nets.

Pre-registers a generic source policy (farthest free gamma principal) and an
output selection criterion (first node with a stable aux-to-aux connection).
No optimized per-output input selection or per-round world resets. This is a
biased finite search, not a proof of universal channel limits.
"""
from __future__ import annotations
import argparse,json,random
from pathlib import Path
from genesis_explorer import random_net
from genesis_kernel import Universe,ARITY,digest,canonical
from g017_channel import run_protocol,distances

N_AGENTS=9;BASE_SEED=50000;PRESTEPS=48


def candidate(index):
    u=random_net(BASE_SEED+index,n_agents=N_AGENTS,capacity=128,fuel=120,open_probability=.5)
    for _ in range(PRESTEPS):
        if not u.active_pairs():break
        if not u.fuel:return None
        try:u.step()
        except RuntimeError:return None
    if u.active_pairs():return None
    ports=[]
    for n,t in sorted(u.agents.items()):
        if t=='epsilon':continue
        for p in (1,2):
            peer=u.wires.get((n,p))
            if peer is None or peer[1]==0:continue
            d=distances(u,n)
            if any(x!=n and s=='gamma' and (x,0) not in u.wires and x in d for x,s in u.agents.items()):
                ports.append((n,p))
    if not ports:return None
    return u,ports[0]


def trial(index):
    item=candidate(index)
    if item is None:return {'index':index,'eligible':False}
    u,anchor=item
    result=run_protocol(pulses=3,material='delta',capacity=128,fuel=200,
                        initial=u.state(),receiver=anchor)
    s=result['summary']
    return {'index':index,'eligible':True,'anchor':list(anchor),
            'initial_hash':digest(u.state()),
            'completed':s['completed_pulses'],
            'native_rewrites':s['total_native_rewrites'],
            'receiver_changes':s['receiver_changes'],
            'receiver_survives':s['receiver_survives'],
            'terminal_locked_final':s['terminal_locked'],
            'final_token':s['final_receiver'],
            'changes':[r.get('receiver_changed',False) for r in result['rounds']]}


def screen(start=0,n=512):
    rows=[trial(i) for i in range(start,start+n)]
    valid=[r for r in rows if r['eligible']]
    counts={'trials':len(rows),'eligible':len(valid),
            'two_changes':sum(r['receiver_changes']>=2 for r in valid),
            'three_changes':sum(r['receiver_changes']>=3 for r in valid),
            'fully_three_pulses':sum(r['completed']==3 for r in valid),
            'ever_changed':sum(r['receiver_changes']>=1 for r in valid),
            'terminal_locked_final':sum(r['terminal_locked_final'] for r in valid)}
    return {'parameters':{'start':start,'n':n,'base_seed':BASE_SEED,'n_agents':N_AGENTS,
                          'prestabilization_steps':PRESTEPS,'input_policy':'farthest_connected_free_gamma',
                          'receiver_policy':'first_aux_to_aux_port','pulse_symbol':'delta',
                          'pulse_count':3},
            'counts':counts,'two_change_witnesses':[r for r in rows if r.get('receiver_changes',0)>=2],
            'rows':rows}


def causal_witness(index):
    item=candidate(index)
    if item is None:raise ValueError('No eligible world')
    u,anchor=item
    rows=[]
    for i in range(3):
        prior=run_protocol(pulses=i,material='delta',capacity=128,fuel=200,
                           initial=u.state(),receiver=anchor,trace=True)
        state=prior['final_state']
        before=run_protocol(pulses=0,capacity=128,fuel=200,
                            initial=state,receiver=anchor)['summary']['final_receiver']
        branches={mat:run_protocol(pulses=1,material=mat,capacity=128,fuel=200,
                                   initial=state,receiver=anchor)['rounds'][0]
                  for mat in ('delta','gamma','epsilon')}
        normalized={}
        for sym,r in branches.items():
            normalized[sym]={'after':r.get('receiver_after',r.get('receiver',before)),
                             'changed':r.get('receiver_changed',False),
                             'rewrites':r.get('native_rewrites',0),
                             'native_rules':r.get('native_rules',[]),
                             'stop':r.get('stop')}
        rows.append({'round':i+1,'before':before,'no_input_after':before,
                     'arms':normalized,
                     'delta_distinct_from_alternatives':all(
                         normalized['delta']['after']!=normalized[s]['after']
                         for s in ('gamma','epsilon'))})
    full=run_protocol(pulses=3,material='delta',capacity=128,fuel=200,
                      initial=u.state(),receiver=anchor,trace=True)
    return {'index':index,'receiver_port':list(anchor),'initial_state':full['initial_state'],
            'initial_hash':digest(full['initial_state']),'rounds':rows,
            'all_delta':full,'causal_limit':'world quiescent prior to each pulse; external injection is experimenter-controlled'}


def label_checks(index,count=32):
    item=candidate(index)
    if item is None:raise ValueError('No witness')
    u,anchor=item
    reference=run_protocol(pulses=3,material='delta',capacity=128,fuel=200,
                           initial=u.state(),receiver=anchor)
    expected=[(r.get('receiver_before'),r.get('receiver_after',r.get('receiver')),r.get('native_rewrites',0)) for r in reference['rounds']]
    bad=[]
    for k in range(count):
        ids=sorted(u.agents);mapped=ids[:];random.Random(10000+k).shuffle(mapped)
        m=dict(zip(ids,mapped))
        rel=Universe(capacity=u.capacity,fuel=u.fuel,next_id=u.next_id)
        rel.agents={m[n]:s for n,s in u.agents.items()}
        for a,b in u.wires.items():
            if a<b:rel.connect((m[a[0]],a[1]),(m[b[0]],b[1]))
        rel.validate()
        r=run_protocol(pulses=3,material='delta',capacity=128,fuel=200,
                       initial=rel.state(),receiver=(m[anchor[0]],anchor[1]))
        observed=[(j.get('receiver_before'),j.get('receiver_after',j.get('receiver')),j.get('native_rewrites',0)) for j in r['rounds']]
        if observed!=expected:bad.append(k)
    return {'tested':count,'passed':count-len(bad),'failed_seeds':bad}


def write_reports(root='.',seeds=512):
    root=Path(root)
    for name,start in [('exploration',0),('holdout',2048)]:
        v=screen(start,seeds)
        (root/f'g017_{name}.json').write_text(json.dumps(v,sort_keys=True,indent=2)+'\n')
    combined=[]
    for name in ('exploration','holdout'):
        v=json.loads((root/f'g017_{name}.json').read_text());combined+=v['two_change_witnesses']
    witnesses={str(item['index']):causal_witness(item['index']) for item in combined}
    (root/'g017_candidate_witnesses.json').write_text(json.dumps(witnesses,sort_keys=True,indent=2)+'\n')
    return {'two_change_witnesses':len(combined),'indices':[i['index'] for i in combined],
            'label_checks':{str(i['index']):label_checks(i['index'],32) for i in combined[:5]}}

if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('command',choices=('screen','verify'))
    a.add_argument('--start',type=int,default=0);a.add_argument('--n',type=int,default=512)
    a.add_argument('--output',default='g017_extra_screen.json');args=a.parse_args()
    data=screen(args.start,args.n)
    if args.command=='screen':Path(args.output).write_text(json.dumps(data,sort_keys=True,indent=2)+'\n')
    else:
        expected=json.loads(Path(args.output).read_text())
        if expected!=data:raise AssertionError('Screen report differs')
    print(canonical(data['counts']))
