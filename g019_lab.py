"""G-019 fixed receiver saturation assays. These are laboratory inputs, not native autonomous messages.

All graph changes after each laboratory input are made by the inherited six laws.
The chosen unique-nearest source policy rejects distance ties rather than using node IDs.
"""
from __future__ import annotations
import json, random, argparse, hashlib
from collections import Counter
from pathlib import Path
from genesis_kernel import Universe, digest, ARITY
from genesis_explorer import random_net
from g017_channel import distances
from g018_search import initial, observed


def structural_colors(u,anchor, rounds=5):
    # Standard port-labeled neighborhood refinement, independent of agent numbering.
    colors={n:hashlib.sha256(f"{s}|{int(n==anchor[0])}".encode()).hexdigest() for n,s in u.agents.items()}
    for _ in range(rounds):
        colors={n:hashlib.sha256(repr((u.agents[n],n==anchor[0],tuple(
            (p,'free') if (n,p) not in u.wires else (p,u.wires[(n,p)][1],colors[u.wires[(n,p)][0]])
            for p in range(ARITY[u.agents[n]]+1)))).encode()).hexdigest() for n in u.agents}
    return colors


def unique_nearest(u, anchor):
    d=distances(u,anchor[0]); c=[(d[n],n) for n,s in u.agents.items() if n != anchor[0] and s=='gamma' and (n,0) not in u.wires and n in d]
    if not c:return None,'no_source'
    best=min(x[0] for x in c)
    ties=[x[1] for x in c if x[0]==best]
    if len(ties)==1:return (ties[0],best),None
    colors=structural_colors(u,anchor)
    values=sorted([(colors[n],n) for n in ties])
    if values[0][0]==values[1][0]:return None,'structural_tie'
    return (values[0][1],best),None


def run_unique(u, anchor, sequence='ddddddd', scheduler='min', seed=0, keep_trace=False):
    u=Universe.from_state(u.state());rng=random.Random(seed)
    rounds=[];events=[];pre_states=[];initial_state=u.state()
    for index,ch in enumerate(sequence,1):
        if anchor[0] not in u.agents:rounds.append({'round':index,'stop':'receiver_lost'});break
        if u.active_pairs():rounds.append({'round':index,'stop':'active_before_input'});break
        src,problem=unique_nearest(u,anchor)
        if problem:rounds.append({'round':index,'stop':problem});break
        before=observed(u,anchor,'dual')
        if keep_trace:pre_states.append(u.state())
        n=u.new_agent({'d':'delta','g':'gamma','e':'epsilon'}[ch]);u.connect((src[0],0),(n,0))
        attach=observed(u,anchor,'dual');changed_by_native=0;rules=Counter();reps=0
        if keep_trace:events.append({'round':index,'type':'external_input','source':src[0],'symbol':ch,'node':n,'state_hash':digest(u.state())})
        for k in range(100):
            pairs=u.active_pairs()
            if not pairs:break
            pair=pairs[0] if scheduler=='min' else pairs[-1] if scheduler=='max' else rng.choice(pairs)
            prev=observed(u,anchor,'dual');rule=u.rewrite(*pair)
            reps+=1;rules[rule]+=1
            if observed(u,anchor,'dual')!=prev:changed_by_native+=1
            if keep_trace:events.append({'round':index,'type':'native_rewrite','pair':list(pair),'rule':rule,'state_hash':digest(u.state())})
        after=observed(u,anchor,'dual')
        stop='quiescent' if not u.active_pairs() else 'step_limit'
        qual=(anchor[0] in u.agents and before != after and before==attach and changed_by_native>0 and stop=='quiescent')
        rounds.append({'round':index,'source_distance':src[1],'input':ch,'before':before,'after_attachment':attach,'after':after,
                       'native_output_changes':changed_by_native,'native_rewrites':reps,'rules':dict(rules),'qualified':qual,'stop':stop,'receiver_survives':anchor[0] in u.agents,'state_hash':digest(u.state())})
        if stop!='quiescent':break
    streak=0
    for row in rounds:
        if row.get('qualified'):streak+=1
        else:break
    result={'receiver':list(anchor),'sequence':sequence,'streak':streak,'completed':sum('input' in r for r in rounds),
            'rounds':rounds,'last_output':observed(u,anchor,'dual'),'final_hash':digest(u.state()),'initial_hash':digest(initial_state)}
    if keep_trace:result.update({'initial_state':initial_state,'pre_round_states':pre_states,'final_state':u.state(),'events':events})
    return result


def relabel(u,anchor,seed):
    ids=sorted(u.agents);new=ids[:];random.Random(seed).shuffle(new)
    rename=dict(zip(ids,new));r=Universe(capacity=u.capacity,fuel=u.fuel,next_id=u.next_id,tick=u.tick)
    r.agents={rename[n]:s for n,s in u.agents.items()}
    for a,b in u.wires.items():
        if a<b:r.connect((rename[a[0]],a[1]),(rename[b[0]],b[1]))
    r.validate()
    return r,(rename[anchor[0]],anchor[1])


def relabel_checks(u,anchor,sequence='ddddddd',count=64):
    orig=run_unique(u,anchor,sequence)
    expected=[(r.get('before'),r.get('after'),r.get('stop'),r.get('native_rewrites')) for r in orig['rounds']]
    bad=[]
    for k in range(count):
        v,a=relabel(u,anchor,400000+k)
        result=run_unique(v,a,sequence)
        got=[(r.get('before'),r.get('after'),r.get('stop'),r.get('native_rewrites')) for r in result['rounds']]
        if got!=expected:bad.append(k)
    return {'tested':count,'passed':count-len(bad),'failed':bad}


def random_candidate(index,size):
    u=random_net(950000+index,n_agents=size,capacity=256,fuel=250,open_probability=.5)
    for _ in range(64):
        if not u.active_pairs():break
        try:u.step()
        except RuntimeError:return None
    if u.active_pairs():return None
    choices=[]
    for n,s in u.agents.items():
        if s=='epsilon':continue
        if not any(u.wires.get((n,p)) and u.wires[(n,p)][1]!=0 for p in (1,2)):continue
        src,problem=unique_nearest(u,(n,1))
        if problem is None:choices.append(n)
    if not choices:return None
    # Select first eligible by structural ranking, but if exact tie cannot break without IDs.
    # For screens, use all eligible or documented first for exploratory mode only.
    return u,[(n,1) for n in choices]


def mutate(u,anchor,seed):
    rng=random.Random(seed);v=Universe.from_state(u.state());rec=anchor[0]
    operation=rng.randrange(7)
    ids=[i for i in v.agents if i!=rec and v.agents[i]!='epsilon']
    edges=[(a,b) for a,b in v.wires.items() if a<b and a[0]!=rec and b[0]!=rec]
    free=[(n,p) for n,s in v.agents.items() for p in range(ARITY[s]+1) if n!=rec and (n,p) not in v.wires]
    if operation==0 and ids:
        n=rng.choice(ids);v.agents[n]='delta' if v.agents[n]=='gamma' else 'gamma'
    elif operation==1 and edges:
        a,b=rng.choice(edges); del v.wires[a];del v.wires[b]
    elif operation==2 and len(free)>=2:
        a,b=rng.sample(free,2);v.connect(a,b)
    elif operation==3 and len(edges)>=2:
        (a,b),(c,d)=rng.sample(edges,2)
        for x,y in ((a,b),(c,d)):del v.wires[x];del v.wires[y]
        x,y=(b,d) if rng.randrange(2) else (b,c)
        try:
            v.connect(a,x);v.connect(y,c if x==d else d)
        except ValueError:return None
    elif operation==4 and free:
        node=v.new_agent(rng.choice(('gamma','delta','epsilon')));port=rng.choice(free)
        v.connect(port,(node,rng.randint(0,ARITY[v.agents[node]])))
    elif operation==5 and free:
        node=v.new_agent(rng.choice(('gamma','delta')));node2=v.new_agent(rng.choice(('gamma','delta')))
        v.connect(rng.choice(free),(node,rng.choice((1,2))));v.connect((node,0),(node2,1))
    elif operation==6 and ids:
        n=rng.choice(ids)
        for p in range(ARITY[v.agents[n]]+1):
            edge=v.wires.pop((n,p),None)
            if edge is not None:v.wires.pop(edge,None)
        del v.agents[n]
    else:return None
    try:v.validate()
    except AssertionError:return None
    for _ in range(32):
        if not v.active_pairs():break
        try:v.step()
        except RuntimeError:return None
    if rec not in v.agents or v.active_pairs():return None
    if any(v.wires.get((rec,p)) is None for p in (1,2)):return None
    return v


def mutational_search(base_indices=(25985,8764,10097),iterations=6000,seed=719):
    rng=random.Random(seed);results=[];best=[]
    for idx in base_indices:
        u,anchor=initial(idx,size=9 if idx==25985 else 13)
        original=run_unique(u,anchor,'d'*9);results.append({'index':idx,'original_streak':original['streak']})
        local=[(u,anchor,original['streak'])];top=original['streak'];hist=Counter();best_state=u.state()
        for it in range(iterations):
            parent=local[rng.randrange(len(local))]
            child=mutate(parent[0],anchor,rng.getrandbits(60))
            if child is None:continue
            response=run_unique(child,anchor,'d'*9)
            hist[response['streak']]+=1
            if response['streak']>top:
                top=response['streak'];best_state=child.state()
            if response['streak']>=max(2,top-1):
                local.append((child,anchor,response['streak']))
                if len(local)>40:
                    local=sorted(local,key=lambda x:x[2],reverse=True)[:20]+rng.sample(local[20:],10)
            if top>=7:break
        results[-1].update({'mutations_attempted':it+1,'streak_hist':dict(hist),'best_streak':top})
        best.append({'index':idx,'streak':top,'anchor':list(anchor),'state':best_state})
    return {'parameters':{'bases':list(base_indices),'iterations_per_base':iterations,'seed':seed},'results':results,'best':best}


if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('command',choices=['mutation','verify']);ap.add_argument('--iterations',type=int,default=6000);ap.add_argument('--output',default='g019_mutation.json');args=ap.parse_args()
    result=mutational_search(iterations=args.iterations)
    if args.command=='mutation':Path(args.output).write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
    else:
        assert json.loads(Path(args.output).read_text())==result
    print({x['index']:x['best_streak'] for x in result['results']})
