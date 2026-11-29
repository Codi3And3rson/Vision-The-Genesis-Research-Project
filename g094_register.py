"""Test coupling of closed recurrent cores to passive indexed register anchors.
A nontrivial return must preserve all anchors, replace core agents, and
permute anchor identities relative to the exact port-indexed core.
"""
from genesis_kernel import Universe
from g064_recurrence import canon, rooted, verify_mapping, native_step
from collections import Counter
from itertools import combinations
import random,json

def fixture(initial,cuts):
    u=Universe.from_state(initial);u.capacity=48;u.fuel=64;u.tick=0
    original=set(u.agents);edges=initial['wires'];anchors=[]
    for i in cuts:
        a,b=map(tuple,edges[i]);del u.wires[a];del u.wires[b]
        for p in (a,b):
            x=u.new_agent('delta');u.connect((x,1),p);anchors.append(x)
    u.validate();return u,original,anchors

def trial(u,original,anchors,policy,depth=40,cap=28):
    initial=u.state();target=canon(u);a=Universe.from_state(initial);key,order=rooted(a,anchors[0]);seen=set();pairs=[]
    for _ in range(depth):
        ps=u.active_pairs()
        assert all(not set(p)&set(anchors) for p in ps)
        if not ps:return 'quiescent',None
        p=ps[0] if policy=='oldest' else min(ps,key=lambda p:(u.agents[p[0]]!=u.agents[p[1]],p))
        if u.agents[p[0]]!=u.agents[p[1]] and len(u.agents)+2>cap:return 'population_bound',None
        u.rewrite(*p);pairs.append(p)
        if len(u.agents)==len(a.agents) and canon(u)==target:
            for root in anchors:
                k,o=rooted(u,root)
                if k!=key:continue
                m=dict(zip(order,o))
                if not verify_mapping(a,u,m) or set(m[x] for x in anchors)!=set(anchors):continue
                perm=[anchors.index(m[x]) for x in anchors]
                if not original&set(u.agents):
                    return ('permuted_return' if perm!=list(range(len(anchors))) else 'fixed_return'),dict(initial=initial,terminal=u.state(),pairs=pairs,mapping=m,anchors=anchors,permutation=perm)
                return 'partial_return',dict(initial=initial,terminal=u.state(),pairs=pairs,mapping=m,anchors=anchors,permutation=perm,remaining_originals=sorted(original&set(u.agents)))
        # distinguish fixed anchor labels in repeat detection
        parts=tuple(rooted(u,x)[0] for x in anchors)
        ck=(canon(u),parts)
        if ck in seen:return 'other_cycle',None
        seen.add(ck)
    return 'step_bound',None

def experiment(entries):
    counts=Counter();w=[];rng=random.Random(94123);configs=0
    for i,r in enumerate(entries):
        s=r['entry'];num=len(s['wires']);two=list(combinations(range(num),2));rng.shuffle(two)
        for cuts in [(x,) for x in range(num)]+two[:12]:
            u,orig,anchors=fixture(s,cuts)
            if len(rooted(u,anchors[0])[1])!=len(u.agents):counts['disconnected_configuration']+=1;continue
            configs+=1
            for policy in ('oldest','cleanup'):
                label,res=trial(Universe.from_state(u.state()),orig,anchors,policy);counts[label]+=1
                if res:w.append(dict(entry=i,cuts=cuts,policy=policy,**res))
    return dict(configurations=configs,counts=dict(counts),witnesses=w)
if __name__=='__main__':
    x=json.load(open('g094_general.json'));d=experiment(x['cycle_entries']);open('g094_register.json','w').write(json.dumps(d,indent=2)+'\n');print(d['configurations'],d['counts'],len(d['witnesses']))
