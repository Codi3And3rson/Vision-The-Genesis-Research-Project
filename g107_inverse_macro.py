"""Inverse macro synthesis: contract one or two commutation grids, then
reconstruct a native annihilation. Verify every admitted macro edge natively.
Search budgets do not constitute closure or growth evidence.
"""
from g107_cycles import *
from g101_invariant import ann_complete,freeports
from g082_inverse import inverse_comm
from g064_recurrence import rooted,matchings
from genesis_kernel import Universe
import random

def targets(n,grids,limit,seed):
    rng=random.Random(seed);seen=set();base=Universe(capacity=8192,fuel=1000000)
    for _ in range(grids):
        p,q,r,s=[base.new_agent(k) for k in ('delta','delta','gamma','gamma')]
        for a,b in (((p,1),(r,1)),((p,2),(s,1)),((q,1),(r,2)),((q,2),(s,2))):base.connect(a,b)
    ports=[(a,0) for a in base.agents]
    for i in range(20000 if n>4 else 1):
        u=clone(base);fs=ports[:]
        for _ in range(n-4*grids):
            a=u.new_agent(rng.choice(('gamma','delta')));x=rng.choice(fs);fs.remove(x);j=rng.randrange(3);u.connect(x,(a,j));fs.extend((a,k) for k in range(3) if k!=j)
        rng.shuffle(fs)
        m=len(fs)//2 if i%2==0 else rng.randrange(len(fs)//2+1)
        layouts=matchings(fs,True) if n==4 else [list(zip(fs[:2*m:2],fs[1:2*m:2]))]
        for es in layouts:
            v=clone(u)
            for x,y in es:v.connect(x,y)
            if mixed_pairs(v) or not v.active_pairs() or 0 in defect(v)[0] or len(rooted(v,1)[1])!=n:continue
            k=canon(v)
            if k in seen:continue
            seen.add(k);yield v
            if len(seen)>=limit:return

def reverse(t,depth=2):
    f=freeports(t);root=canon(t);front={root:t};seen=set();rows=[];stats=Counter()
    for d in range(1,depth+1):
        nxt={}
        for u in front.values():
            for v,p in inverse_comm(u):
                v=clone(v);w=clone(v);assert w.rewrite(*p)=='gamma-delta' and canon(w)==canon(u);stats['inverse_comm_roundtrips']+=1
                nxt.setdefault(canon(v),v)
        for v in nxt.values():
            r=normalize(v,pop=64,steps=16)
            if r['status']!='mixed_normal' or canon(clone(r['terminal']))!=root or len(r['pairs'])!=d:stats['reverse_mixed_reject']+=1;continue
            stats['mixed_predecessors']+=1
            for s,p,mode in ann_complete(v):
                stats['ann_labelled']+=1
                if freeports(s)!=f or mixed_pairs(s):stats['not_mixed_normal']+=1;continue
                if 0 in defect(s)[0]:stats['one_sided']+=1;continue
                if len(rooted(s,min(s.agents))[1])!=len(s.agents):stats['disconnected']+=1;continue
                s=clone(s);w=clone(s);rule=w.rewrite(*p)
                if canon(w)!=canon(v):stats['invalid_splice']+=1;continue
                k=canon(s)
                if k in seen:stats['duplicate']+=1;continue
                seen.add(k);stats['verified_macro']+=1
                r=normalize(w,pop=64,steps=16);assert r['status']=='mixed_normal' and len(r['pairs'])==d and canon(clone(r['terminal']))==root
                rows.append(dict(initial=s.state(),target=t.state(),pairs=[p]+r['pairs'],ann_mode=mode,commutations=d,delta=2*d-2,rule=rule))
        front=nxt
    return rows,dict(stats)

def experiment():
    stats=Counter();family=[];rows=[];seen=set();ts=[]
    for n,g,l in ((4,1,100),(6,1,16),(8,1,16),(8,2,16),(10,2,12)):
        a=Counter();i=0
        for t in targets(n,g,l,107000+n*10+g):
            i+=1;rs,c=reverse(t);stats.update(c);a.update(c);ts.append(dict(n=n,grids=g,state=t.state()))
            for r in rs:
                k=canon(clone(r['initial']))
                if k in seen:stats['global_duplicate']+=1;continue
                seen.add(k);r['family']=[n,g];rows.append(r)
        family.append(dict(n=n,grids=g,targets=i,stats=dict(a)));print(n,g,i,dict(a),flush=True)
    return dict(stats=dict(stats),families=family,targets=ts,rows=rows)

if __name__=='__main__':
    r=experiment();write('g107_inverse.json',r);print('unique',len(r['rows']),r['stats'],flush=True)
