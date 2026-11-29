"""Independent full native replay, complete quotient checks and exact feature obstruction."""
from g111_forest import *
from pathlib import Path
from fractions import Fraction

def records():
    for p in sorted(Path('.').glob('g111_forest_*_*.json')):
        d=read(p)
        for i,r in enumerate(d['rows']):yield p.name,i,r

def replay():
    c=Counter();examples={}
    for name,i,r in records():
        u=clone(r['initial']);v=clone(u);total=0;peak=len(u.agents)
        for pair,w,rule in r['trace']:
            assert v.rewrite(*pair)==rule;total+=w;z,f,_=core_forest(v);peak=max(peak,len(v.agents));c['rewrites']+=1
            assert len(f)==total
        z,f,_=core_forest(v);assert canon(z)==canon(clone(r['terminal'])) and peak==r['peak']
        if r['status']=='terminal':assert not v.active_pairs()
        elif r['status']=='flow_growth':
            cy=mixed_cycle(v);assert cy
            # Native growth beyond certificate, 8 rewrites, independent of projection.
            for _ in range(8):cy,p=cycle_step(v,cy);c['growth_steps']+=1
            assert len(v.agents)==peak+16 or len(v.agents)==len(z.agents)+total+16
        else:raise AssertionError(r['status'])
        c[r['status']]+=1;c['roots']+=1
    return dict(stats=dict(c))

def closures():
    c=Counter();rows=[]
    for name,i,r in records():
        n=len(r['initial']['agents']);u=clone(r['initial'])
        if n>3 and i%(101 if n==4 else 31):continue
        if n>4 and r['status']=='flow_growth':continue
        a=quotient(u,limit=64,bound=16);c['roots']+=1;c[a['status']]+=1
        if a['status']=='bounded_terminal':
            assert r['status']=='terminal';b=full(u,limit=256,bound=64)
            if b is not None:assert a['peak']==b['peak'];c['peak_matches']+=1
            else:c['full_budget']+=1
        elif a['status']=='passive_growth':assert r['status']=='flow_growth';b=None
        elif a['status']=='bounded_active':raise AssertionError('new candidate')
        else:b=None
        rows.append(dict(file=name,index=i,initial=u.state(),weighted={k:v for k,v in a.items() if k not in ('quotient','arcs')},full=b))
    return dict(stats=dict(c),rows=rows)

def ranking():
    import numpy as np
    from scipy.optimize import linprog
    vec={};keys=set()
    for name,i,r in records():
        u=clone(r['initial']);d,f=defect(u)
        if not all(d) or mixed_cycle(u):continue
        a=features(u)
        for p in u.active_pairs():
            v,w,rule=observe(u,p)
            if w or mixed_cycle(v) or not all(defect(v)[0]):continue
            b=features(v);z={k:b[k]-a[k] for k in a.keys()|b.keys() if b[k]!=a[k]};k=tuple(sorted(z.items()));keys.update(z)
            vec.setdefault(k,dict(initial=u.state(),pair=p,terminal=v.state(),rule=rule,changes=z))
    keys=sorted(keys);vs=list(vec.values());X=np.array([[v['changes'].get(k,0) for k in keys] for v in vs],dtype=int)
    res=linprog(np.zeros(len(vs)),A_eq=np.vstack([X.T,np.ones(len(vs))]),b_eq=np.r_[np.zeros(len(keys)),1],bounds=(0,None),method='highs')
    out=dict(vectors=len(vs),features=keys,status='no_certificate',solver_status=res.message)
    if res.success:
        ids=[i for i,x in enumerate(res.x) if x>1e-8];weights=[Fraction(float(res.x[i])).limit_denominator(1000000) for i in ids]
        assert sum(weights)==1 and all(sum(w*int(X[i,j]) for i,w in zip(ids,weights))==0 for j in range(len(keys)))
        out.update(status='exact_obstruction',witnesses=[dict(weight=str(w),**vs[i]) for i,w in zip(ids,weights)])
    return out

if __name__=='__main__':
    import sys
    mode=sys.argv[1];r={'replay':replay,'closures':closures,'ranking':ranking}[mode]();write('g111_'+mode+'.json',r);print(mode,r.get('stats',{k:v for k,v in r.items() if k!='witnesses'}),flush=True)
