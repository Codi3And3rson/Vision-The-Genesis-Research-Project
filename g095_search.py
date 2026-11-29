"""Bounded recurrent candidates from new mixed/partial initial graphs."""
import random,json
from collections import Counter
from genesis_kernel import Universe, ARITY
from g064_recurrence import canon,rooted
from g095_homeostasis import audit

def generate(n,attempts,seed):
    rng=random.Random(seed);seen=set()
    for i in range(attempts):
        kinds=['gamma','delta']+[rng.choice(('gamma','gamma','delta','delta','epsilon')) for _ in range(n-2)]
        u=Universe(capacity=64,fuel=1000)
        for k in kinds:u.new_agent(k)
        u.connect((1,0),(2,0));ports=[(a,p) for a in u.agents for p in range(ARITY[u.agents[a]]+1) if (a,p) not in ((1,0),(2,0))];rng.shuffle(ports)
        # permit partial interfaces, bias to closed graphs
        holes=rng.choice((0,0,0,2,4))
        ports=ports[:max(0,len(ports)-holes)]
        for a,b in zip(ports[::2],ports[1::2]):u.connect(a,b)
        if len(rooted(u,1)[1])!=n:continue
        k=canon(u)
        if k in seen:continue
        seen.add(k);yield u

def screen(initial,steps=32,cap=24):
    u=Universe.from_state(initial);seen={canon(u):0};states=[u.state()];pairs=[]
    for _ in range(steps):
        ps=u.active_pairs()
        if not ps:return 'quiescent',None
        p=min(ps,key=lambda p:(set(u.agents[x] for x in p)=={'gamma','delta'},p))
        u.rewrite(*p);pairs.append(p)
        if len(u.agents)>cap:return 'overflow',None
        k=canon(u)
        if k in seen:
            i=seen[k];return 'recurrent',dict(entry=states[i],pairs=pairs[i:],terminal=u.state())
        seen[k]=len(pairs);states.append(u.state())
    return 'step_bound',None

def run(n,attempts):
    c=Counter();seen=set();w=[]
    for u in generate(n,attempts,9500+n):
        c['unique']+=1;status,r=screen(u.state());c[status]+=1
        if r:
            k=canon(Universe.from_state(r['entry']))
            if k in seen:continue
            seen.add(k);a=audit(r['entry'],bound=24,limit=800);c['audit:'+a['status']]+=1;w.append(dict(**r,audit=a))
    return dict(n=n,attempts=attempts,counts=dict(c),witnesses=w)
if __name__=='__main__':
    import sys
    n,attempts=map(int,sys.argv[1:]);r=run(n,attempts);open(f'g095_search_{n}.json','w').write(json.dumps(r,indent=2)+'\n');print(n,r['counts'],flush=True)
