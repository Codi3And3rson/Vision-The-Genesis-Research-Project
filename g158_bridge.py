"""Directed search: first annihilation releases a completely old daughter.
Enumerate every target wire and orientation for each sampled lifetime skeleton.
"""
from g158_search import target,spec
from g158_inverse import *

def run():
    rng=random.Random(158102);d=target();gs=daughter_groups(d);stats=collections.Counter();rows=[];examples={}
    for M in (8,10,12):
        c=collections.Counter()
        for j in range(24):
            # Annihilation first; remap all event indices consistently.
            order,a,ds,donors=spec(d,M,12,rng,gs);q=next(i for i,x in enumerate(order) if x=='D');ix=[q]+[i for i in range(len(order)) if i!=q];perm={x:i for i,x in enumerate(ix)};order=[order[i] for i in ix]
            # Consumption incidences are keyed by event as well as species.
            oldorder=[None]*len(ix)
            for k,i in enumerate(ix):oldorder[i]=order[k]
            by={};
            for sp in ('gamma','delta'):
                it=iter(a[sp]);by[sp]={i:[next(it) for _ in range(1 if k=='M' else 2 if k==sp[0].upper() else 0)] for i,k in enumerate(oldorder)}
            f=lambda s:(perm[s[0]],s[1]);assign={sp:[f(s) for i in ix for s in by[sp][i]] for sp in a};ds={x:f(s) for x,s in ds.items()};donors=[f(s) for s in donors]
            st,ev,m,o,old=donor_build(order,assign,donors);dm={x:o[s] for x,s in ds.items()};p=ev[0][0];assert set(p)<=set(st[0]);
            for x,y in wires(d):
                for i in (1,2):
                    for flip in (0,1):
                        seed={}
                        for v,w in wires(d):
                            if (v,w)==(x,y):continue
                            put(seed,(dm[v[0]],v[1]),(dm[w[0]],w[1]))
                        X,Y=(x,y) if flip==0 else (y,x);put(seed,(dm[X[0]],X[1]),(p[0],i));put(seed,(dm[Y[0]],Y[1]),(p[1],i));z=solve_bi(st,ev,m,dm,d,seed=seed);status=z['status'];c[status]+=1;c.update(z['stats']);examples.setdefault(status,dict(M=M,order=order,assign=assign,slots=ds,donor_slots=donors,seed=edges(seed),result=z))
                        if not status.startswith('reject_'):rows.append(dict(M=M,order=order,assign=assign,slots=ds,donor_slots=donors,seed=edges(seed),result=z))
        stats.update(c);print(M,dict(c),flush=True)
    return dict(stats=dict(stats),examples=examples,nonrejections=rows)
if __name__=='__main__':dump('g158_bridge.json',run());print(load('g158_bridge.json')['stats'])
