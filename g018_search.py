"""G-018: finite search for three live changes at one fixed native receiver port.

Original Universe.rewrite is used without modification. All input attachments are external.
This is a controlled laboratory assay, not spontaneous communication or autonomy.
"""
from __future__ import annotations
import argparse
import json
import random
from collections import Counter
from pathlib import Path
from genesis_explorer import random_net
from genesis_kernel import Universe, ARITY, digest
from g016_port import token
from g017_channel import distances

BASE_SEED=50000
SYMBOLS=('gamma','delta','epsilon')


def initial(index, *, size=9, open_probability=.5, receiver_policy='first'):
    u=random_net(BASE_SEED+index,n_agents=size,capacity=256,fuel=250,open_probability=open_probability)
    while u.active_pairs() and u.fuel and u.tick<64:
        try: u.step()
        except RuntimeError: return None
    if u.active_pairs(): return None
    choices=[]
    for n,s in sorted(u.agents.items()):
        if s=='epsilon':continue
        for p in (1,2):
            peer=u.wires.get((n,p))
            if peer is None or peer[1]==0:continue
            d=distances(u,n)
            if any(t=='gamma' and i!=n and (i,0) not in u.wires and i in d for i,t in u.agents.items()):
                choices.append((n,p))
    if not choices:return None
    if receiver_policy=='first': anchor=choices[0]
    elif receiver_policy=='last':anchor=choices[-1]
    elif receiver_policy=='deep':anchor=max(choices,key=lambda a:(max(distances(u,a[0]).values()),-a[0],-a[1]))
    else:raise ValueError('receiver_policy')
    return u,anchor


def source_port(u, anchor, policy='farthest'):
    d=distances(u,anchor[0]); pool=[(i,d[i]) for i,s in u.agents.items()
         if i!=anchor[0] and s=='gamma' and (i,0) not in u.wires and i in d]
    if not pool:return None
    if policy=='farthest': return min(pool,key=lambda x:(-x[1],x[0]))
    if policy=='nearest': return min(pool,key=lambda x:(x[1],x[0]))
    if policy=='middle': return sorted(pool,key=lambda x:(x[1],x[0]))[len(pool)//2]
    raise ValueError('source policy')


def observed(u, anchor, readout='single'):
    if readout=='single':return token(u,anchor)
    if readout=='dual':return {'port1':token(u,(anchor[0],1)),'port2':token(u,(anchor[0],2))}
    raise ValueError('unknown readout')


def run(u, anchor, sequence='ddd', *, source_policy='farthest',scheduler='min',
        rng_seed=0,trace=False,max_steps_per_round=64,readout='single'):
    """Three pulses on the SAME graph. Quiescence required before each pulse."""
    if any(c not in 'dge' for c in sequence):raise ValueError('bad sequence')
    u=Universe.from_state(u.state())
    rng=random.Random(rng_seed)
    initial_state=u.state();rounds=[];events=[]
    for round_no,c in enumerate(sequence,1):
        input_sym={'d':'delta','g':'gamma','e':'epsilon'}[c]
        before=observed(u,anchor,readout)
        if u.active_pairs():
            rounds.append({'round':round_no,'stop':'active_before_input','before':before});break
        selected=source_port(u,anchor,source_policy)
        if selected is None:
            rounds.append({'round':round_no,'stop':'no_available_source','before':before});break
        source,distance=selected
        input_node=u.new_agent(input_sym)
        u.connect((source,0),(input_node,0))
        after_attachment=observed(u,anchor,readout)
        if trace:events.append({'round':round_no,'kind':'external_input','symbol':input_sym,'source':source,'node':input_node,'state_hash':digest(u.state())})
        rewrites=0;native_output_changes=0;rule_counts=Counter();stop='quiescent';
        for _ in range(max_steps_per_round):
            if not u.active_pairs():break
            pair=u.active_pairs();a,b=(pair[0] if scheduler=='min' else pair[-1] if scheduler=='max' else rng.choice(pair))
            prev=observed(u,anchor,readout)
            try: rule=u.rewrite(a,b)
            except RuntimeError:stop='capacity_limited';break
            rewrites+=1;rule_counts[rule]+=1
            if observed(u,anchor,readout)!=prev:native_output_changes+=1
            if trace:events.append({'round':round_no,'kind':'native_rewrite','pair':[a,b],'rule':rule,'state_hash':digest(u.state())})
        else:
            if u.active_pairs():stop='step_limit'
        after=observed(u,anchor,readout)
        rounds.append({'round':round_no,'input':input_sym,'before':before,'after_attachment':after_attachment,
          'after':after,'receiver_survives':anchor[0] in u.agents,'source_distance':distance,
          'attachment_changed_output':before!=after_attachment,'receiver_changed':before!=after,
          'native_output_changes':native_output_changes,'native_rewrites':rewrites,
          'rules':dict(rule_counts),'stop':stop,'state_hash':digest(u.state())})
        if stop!='quiescent' or anchor[0] not in u.agents:break
    qualified=all(r.get('receiver_survives') and r.get('receiver_changed') and
       r.get('native_output_changes',0)>0 and not r.get('attachment_changed_output',True)
       and r.get('stop')=='quiescent' for r in rounds) and len(rounds)==len(sequence)
    result={'sequence':sequence,'source_policy':source_policy,'scheduler':scheduler,
         'receiver_port':list(anchor),'completed':sum('input' in x for x in rounds),
         'changes':sum(bool(x.get('receiver_changed')) for x in rounds),
         'native_changes':sum(x.get('native_output_changes',0) for x in rounds),
         'all_rounds_qualified':qualified,'rounds':rounds,'final_token':observed(u,anchor,readout),
         'final_hash':digest(u.state()),'receiver_survives':anchor[0] in u.agents}
    if trace:result.update({'initial_state':initial_state,'final_state':u.state(),'events':events})
    return result


def counterfactual(u, anchor, actual_sequence, source_policy='farthest',readout='single'):
    """At each round, replace ONLY current input, starting from actual evolving pre-round graph."""
    current=Universe.from_state(u.state())
    results=[]
    for c in actual_sequence:
        before=observed(current,anchor,readout)
        branches={x:run(current,anchor,x,source_policy=source_policy,readout=readout)['rounds'][0] for x in 'dge'}
        actual=branches[c]
        distinct=all(actual.get('after')!=branches[x].get('after') for x in 'dge' if x!=c)
        results.append({'input':c,'before':before,'arms':{x:{'after':br.get('after'),'native_rewrites':br.get('native_rewrites'),'changed':br.get('receiver_changed'),'stop':br.get('stop')} for x,br in branches.items()},'distinct_from_alternatives':distinct})
        actual_run=run(current,anchor,c,source_policy=source_policy,trace=True,readout=readout)
        current=Universe.from_state(actual_run['final_state'])
    return results


def screen(*,start=0,n=1024,size=9,sequence='ddd',source_policy='farthest',receiver_policy='first', open_probability=.5,readout='single'):
    rows=[]
    for i in range(start,start+n):
        candidate=initial(i,size=size,open_probability=open_probability,receiver_policy=receiver_policy)
        if candidate is None:
            rows.append({'index':i,'eligible':False});continue
        u,anchor=candidate
        result=run(u,anchor,sequence=sequence,source_policy=source_policy,readout=readout)
        rows.append({'index':i,'eligible':True,'anchor':list(anchor),
                'completed':result['completed'],'changes':result['changes'],
                'native_changes':result['native_changes'],'all_rounds_qualified':result['all_rounds_qualified'],
                'survives':result['receiver_survives'],
                'terminal':result['final_token'].get('peer_port')==0 if readout=='single' else any(y.get('peer_port')==0 for y in result['final_token'].values()),
                'stop':[r.get('stop') for r in result['rounds']]})
    eligible=[r for r in rows if r['eligible']]
    stats={'generated':n,'eligible':len(eligible),'one_change':sum(r['changes']>=1 for r in eligible),
           'two_changes':sum(r['changes']>=2 for r in eligible),
           'three_changes_raw':sum(r['changes']>=3 for r in eligible),
           'all_rounds_qualified':sum(r['all_rounds_qualified'] for r in eligible),
           'four_changes_raw':sum(r['changes']>=4 for r in eligible),
           'four_surviving_receiver':sum(r['changes']>=4 and r['survives'] for r in eligible),
           'two_surviving_receiver':sum(r['changes']>=2 and r['survives'] for r in eligible)}
    return {'parameters':{'start':start,'n':n,'size':size,'sequence':sequence,'source_policy':source_policy,'receiver_policy':receiver_policy,'open_probability':open_probability,'readout':readout},
         'stats':stats,'witnesses':[r for r in eligible if r['changes']>=2],'rows':rows}


if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--start',type=int,default=0);ap.add_argument('--n',type=int,default=1024)
    ap.add_argument('--size',type=int,default=9);ap.add_argument('--sequence',default='ddd')
    ap.add_argument('--source-policy',default='farthest');ap.add_argument('--receiver-policy',default='first')
    ap.add_argument('--open-probability',type=float,default=.5);ap.add_argument('--readout',choices=('single','dual'),default='dual');ap.add_argument('--output',default='g018_screen.json');args=ap.parse_args()
    data=screen(start=args.start,n=args.n,size=args.size,sequence=args.sequence,source_policy=args.source_policy,receiver_policy=args.receiver_policy,open_probability=args.open_probability,readout=args.readout)
    Path(args.output).write_text(json.dumps(data,sort_keys=True,indent=2)+'\n')
    print(json.dumps(data['stats']))
