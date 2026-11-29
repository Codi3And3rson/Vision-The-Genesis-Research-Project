"""Native structural copying with a finite preinstalled delta controller.
Open rooted gamma/epsilon nets only. No edits after initial state.
"""
from genesis_kernel import Universe, ARITY
from g064_recurrence import rooted, matchings
from collections import Counter
from functools import lru_cache
import random,json

@lru_cache(None)
def shapes(n):
    if n==0:return (None,)
    return tuple((a,b) for j in range(n) for a in shapes(j) for b in shapes(n-1-j))

def payload(shape,paired=(),leaf_species='epsilon'):
    u=Universe(capacity=10000,fuel=1000000);tips=[]
    def build(t):
        x=u.new_agent('gamma')
        for i,s in enumerate(t,1):
            if s is None:tips.append((x,i))
            else:u.connect((x,i),(build(s),0))
        return x
    if shape is None:r=u.new_agent(leaf_species);assert not paired
    else:
        r=build(shape);used=set()
        for i,j in paired:
            assert i!=j and not used.intersection((i,j));used.update((i,j));u.connect(tips[i],tips[j])
        for i,p in enumerate(tips):
            if i not in used:u.connect(p,(u.new_agent('epsilon'),0))
    assert [p for a,s in u.agents.items() for p in [(a,i) for i in range(ARITY[s]+1)] if p not in u.wires]==[(r,0)]
    return u,r

def random_payload(rng,n):
    def shape(k):
        if not k:return None
        j=rng.randrange(k);return shape(j),shape(k-1-j)
    t=shape(n);ls=list(range(n+1));rng.shuffle(ls);f=rng.randrange(len(ls)//2+1) if n else 0
    return t,tuple(tuple(ls[i:i+2]) for i in range(0,2*f,2))

def trial(shape,paired,depth,policy,seed,keep=False):
    u,r=payload(shape,paired);reference=rooted(u,r)[0];original=set(u.agents);n=sum(s=='gamma' for s in u.agents.values());e=sum(s=='epsilon' for s in u.agents.values());f=len(paired)
    def control(d):
        x=u.new_agent('delta')
        if d>1:
            for i in (1,2):u.connect((x,i),(control(d-1),0))
        return x
    c=control(depth);u.connect((r,0),(c,0));initial=u.state();rng=random.Random(seed);trace=[];rules=Counter();peak=len(u.agents)
    factor=2**depth-1;expected=factor*(n+e+f)
    for _ in range(expected+1):
        ps=u.active_pairs()
        if not ps:break
        p=ps[0] if policy=='min' else ps[-1] if policy=='max' else rng.choice(ps)
        rules[u.rewrite(*p)]+=1;trace.append(p);peak=max(peak,len(u.agents))
    assert not u.active_pairs() and len(trace)==expected,(n,e,f,depth,len(trace),expected)
    assert rules==Counter({'gamma-delta':factor*n,'delta-epsilon':factor*e,'delta-delta':factor*f})
    free=[(a,i) for a,s in u.agents.items() for i in range(ARITY[s]+1) if (a,i) not in u.wires];assert len(free)==2**depth and all(i==0 for a,i in free)
    seen=set()
    for a,i in free:
        code,order=rooted(u,a);assert code==reference and not seen.intersection(order);seen.update(order)
    assert seen==set(u.agents) and not original.intersection(seen) and not any(s=='delta' for s in u.agents.values())
    row=dict(n=n,e=e,f=f,depth=depth,policy=policy,seed=seed,steps=len(trace),copies=len(free),peak=peak,initial_agents=len(initial['agents']),final_agents=len(u.agents),rules=dict(rules))
    if keep:row.update(initial=initial,trace=trace,final=u.state(),payload_code=reference)
    return row

def run():
    rows=[];saved=[];rng=random.Random(179002)
    for n in range(5):
        for t in shapes(n):
            for pairs in (matchings(list(range(n+1)),True) if n else [()]):
                for policy in ('min','random'):
                    rows.append(trial(t,pairs,1,policy,rng.randrange(10**8)))
    for n in (6,12,24,48):
        for d in (1,2,3):
            t,p=random_payload(rng,n)
            for policy in ('min','max','random'):
                row=trial(t,p,d,policy,rng.randrange(10**8),True);saved.append(row);rows.append({k:v for k,v in row.items() if k not in ('initial','trace','final','payload_code')})
    # Negative control: delta is not a transparently copyable payload by this method.
    u=Universe();r=u.new_agent('delta');c=u.new_agent('delta');u.connect((r,0),(c,0))
    for i in (1,2):u.connect((r,i),(u.new_agent('epsilon'),0))
    initial=u.state();assert u.rewrite(r,c)=='delta-delta';assert len(u.agents)==2 and set(u.agents.values())=={'epsilon'}
    stats=Counter();by=Counter()
    for row in rows:stats.update(trials=1,steps=row['steps'],copies=row['copies'],feedback_trials=int(row['f']>0));by[row['depth']]+=1
    return dict(stats=dict(stats),depths=dict(by),rows=rows,certificates=saved,negative=dict(initial=initial,trace=[(r,c)],final=u.state()))
if __name__=='__main__':
    z=run();open('g179_copy.json','w').write(json.dumps(z,separators=(',',':'))+'\n');print(z['stats'],z['depths'])
