"""Exact local port-incidence audit, and reproducible integer potential bounds.
Native binary rules only. No graph mutation during a trace except Universe.rewrite.
"""
from g159_search import *
from fractions import Fraction
TYPES=tuple((s,i) for s in ('gamma','delta') for i in range(3))
KINDS=tuple(itertools.combinations_with_replacement(range(6),2))
INDEX={k:i for i,k in enumerate(KINDS)}

def signature(u):
    out=[0]*len(KINDS)
    for (a,i),(b,j) in wires(u):
        x=TYPES.index((u.agents[a],i));y=TYPES.index((u.agents[b],j));out[INDEX[tuple(sorted((x,y)))]]+=1
    return tuple(out)

def same_aux(v,sp):
    off=0 if sp=='gamma' else 3
    return sum(v[INDEX[(i,j)]] for i,j in ((off+1,off+1),(off+1,off+2),(off+2,off+2)))

def partitions(xs):
    if not xs:yield (),();return
    x,*rest=xs
    for pairs,ext in partitions(rest):yield pairs,(x,)+ext
    for i,y in enumerate(rest):
        for pairs,ext in partitions(rest[:i]+rest[i+1:]):yield ((x,y),)+pairs,ext

def fixtures():
    for sp,t in (('gamma','delta'),('gamma','gamma'),('delta','delta')):
        for pairs,ext in partitions([(1,1),(1,2),(2,1),(2,2)]):
            for labels in itertools.product(TYPES,repeat=len(ext)):
                u=Universe(capacity=32,fuel=32);u.new_agent(sp);u.new_agent(t);u.connect((1,0),(2,0))
                for a,b in pairs:u.connect(a,b)
                for p,(s,i) in zip(ext,labels):u.connect(p,(u.new_agent(s),i))
                yield sp+'-'+t,u

def audit():
    stats=collections.Counter();hist=collections.defaultdict(collections.Counter);sigs=collections.defaultdict(set)
    for rule,u in fixtures():
        before=signature(u);assert u.rewrite(1,2)==rule;after=signature(u);v=tuple(b-a for a,b in zip(before,after));g= same_aux(v,'gamma');d=same_aux(v,'delta')
        assert g<=(2 if rule=='delta-delta' else 0);assert d<=(2 if rule=='gamma-gamma' else 0)
        stats[rule]+=1;hist[rule][(g,d)]+=1;sigs[rule].add(v)
    return dict(fixtures=dict(stats),hist={r:[[list(k),v] for k,v in sorted(h.items())] for r,h in hist.items()},signatures={r:sorted(s) for r,s in sigs.items()})

def bounds():
    rows=[]
    for r in load('g136_cores.json')['rows']:
        u=clone(r['min_state']);v=signature(u);p=collections.Counter(u.agents.values());g,d=p['gamma'],p['delta'];ga,da=same_aux(v,'gamma'),same_aux(v,'delta')
        # gamma annihilation can increase delta AA only; delta annihilation gamma AA only.
        ag=(da+1)//2;ad=(ga+1)//2;m=max(g+2*ag,d+2*ad);assert (g-d)%2==0
        if (m-g)%2:m+=1
        rows.append(dict(id=r['id'],gamma=g,delta=d,gamma_aux=ga,delta_aux=da,mixed=m,gamma_ann=(m-g)//2,delta_ann=(m-d)//2,events=2*m-(g+d)//2,signature=v))
    return rows

def check_potential(data):
    for r in data['lp']:
        weights=list(map(Fraction,r['weights']));assert len(weights)==len(KINDS)
        assert all(sum(a*b for a,b in zip(weights,s))<=1 for vs in data['audit']['signatures'].values() for s in vs)
        b=next(x for x in data['bounds'] if x['id']==r['id']);assert str(sum(a*b for a,b in zip(weights,b['signature'])))==r['lower_bound']

def run():
    import numpy as np
    from scipy.optimize import linprog
    a=audit();bs=bounds();vectors=np.array([s for vs in a['signatures'].values() for s in vs]);out=[]
    for b in bs:
        y=linprog(-np.array(b['signature']),A_ub=vectors,b_ub=np.ones(len(vectors)),bounds=[(None,None)]*len(KINDS),method='highs');assert y.success,y.message
        weights=[Fraction(float(x)).limit_denominator(10000) for x in y.x];mx=max(sum(x*z for x,z in zip(weights,s)) for s in vectors.tolist());assert mx<=1
        v=sum(x*z for x,z in zip(weights,b['signature']));out.append(dict(id=b['id'],weights=list(map(str,weights)),lower_bound=str(v),lp_value=-y.fun))
    data=dict(audit=a,bounds=bs,lp=out);check_potential(data);return data
if __name__=='__main__':
    data=run();save('g160_ports.json',data);print(data['audit']['fixtures'],{r:len(v) for r,v in data['audit']['signatures'].items()});print(data['bounds']);print(data['lp'])
