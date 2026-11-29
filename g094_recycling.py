"""G094: closed feedback recurrence search using unchanged native rules."""
from collections import Counter, deque
from itertools import product
import random,json
from genesis_kernel import Universe, digest
from g064_recurrence import canon, rooted, mapping, verify_mapping, matchings, native_step

FIXED=(((1,1),(1,2)),((2,1),(2,2)),((2,0),(3,0)),((1,0),(3,1)),((3,2),(4,0)))
def build(kinds,edges,capacity=40,fuel=64):
    u=Universe(capacity=capacity,fuel=fuel)
    for k in kinds:u.new_agent(k)
    for a,b in edges:u.connect(a,b)
    u.validate();return u

def feedback_candidates(n, sample=0, seed=940):
    """Fix G093's C,R,W,S boundary, enumerate/sample every remaining wire matching."""
    fixed={p for e in FIXED for p in e}
    ports=[(i,p) for i in range(1,n+1) for p in range(3) if (i,p) not in fixed]
    rng=random.Random(seed);seen=set()
    if sample:
        def raw():
            for _ in range(sample):
                t=ports[:];rng.shuffle(t)
                yield tuple(rng.choice(('gamma','delta')) for _ in range(n-4)),tuple(zip(t[::2],t[1::2]))
    else:
        def raw():
            for tail in product(('gamma','delta'),repeat=n-4):
                for es in matchings(ports,False):yield tail,es
    for tail,es in raw():
        u=build(('gamma','gamma','gamma','delta')+tail,FIXED+es)
        if u.active_pairs()!=[(2,3)] or len(rooted(u,1)[1])!=n:continue
        key=canon(u)
        if key in seen:continue
        seen.add(key);yield u

def walk(initial,policy,steps=48,peak_bound=24):
    u=Universe.from_state(initial);orig=set(u.agents);target=canon(u);hist={target:0};pairs=[];peak=len(u.agents)
    for _ in range(steps):
        ps=u.active_pairs()
        if not ps:return 'quiescent',None
        if policy=='oldest':p=ps[0]
        else:p=min(ps,key=lambda p:((u.agents[p[0]]!=u.agents[p[1]]) if policy=='cleanup' else (u.agents[p[0]]==u.agents[p[1]]),p))
        if u.agents[p[0]]!=u.agents[p[1]] and len(u.agents)+2>peak_bound:return 'population_bound',None
        u.rewrite(*p);pairs.append(p);peak=max(peak,len(u.agents));key=canon(u)
        if key==target:
            m=mapping(Universe.from_state(initial),u);assert m and verify_mapping(Universe.from_state(initial),u,m)
            return ('full_return' if not orig&set(u.agents) else 'partial_return'),dict(pairs=pairs,terminal=u.state(),mapping=m,peak=peak)
        if key in hist:return 'other_cycle',None
        hist[key]=len(pairs)
    return 'step_bound',None

def search(n,sample=0,seed=940):
    counts=Counter();witnesses=[];candidates=0
    for u in feedback_candidates(n,sample,seed):
        candidates+=1;s=u.state()
        for policy in ('cleanup','oldest','commute'):
            status,w=walk(s,policy);counts[policy+':'+status]+=1
            if w is not None:witnesses.append(dict(initial=s,policy=policy,status=status,**w))
    return dict(n=n,raw_samples=sample,seed=seed,candidates=candidates,counts=dict(counts),witnesses=witnesses)
if __name__=='__main__':
    import sys
    n=int(sys.argv[1]);sample=int(sys.argv[2]) if len(sys.argv)>2 else 0
    d=search(n,sample);open(f'g094_search_{n}.json','w').write(json.dumps(d,indent=2)+'\n');print(n,d['candidates'],d['counts'],len(d['witnesses']))
