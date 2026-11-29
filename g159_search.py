"""Exhaustive single-cut search for small bypass roots at the minimum 264 ledger.
Additional larger roots are sampled; their search is also complete at this ledger.
"""
import random,json,collections,itertools
from pathlib import Path
from g159_strands import *
from g064_recurrence import matchings
def random_root(rng,n):
    # Same sampling protocol as G-155, without loading unrelated solvers.
    u=Universe(capacity=130,fuel=1000000)
    for i in range(n):u.new_agent('gamma' if i==0 else 'delta' if i==1 else rng.choice(('gamma','delta')))
    ps=[(a,i) for a in u.agents for i in range(3) if (a,i) not in ((1,0),(2,0))];rng.shuffle(ps);u.connect((1,0),(2,0))
    for x,y in zip(ps[::2],ps[1::2]):u.connect(x,y)
    return u

def load(n):return json.loads(Path(n).read_text())
def save(n,z):Path(n).write_text(json.dumps(z,indent=2)+'\n')
def roots4():
    seen=set();c=collections.Counter()
    for n in (2,4):
        for kinds in itertools.product(('gamma','delta'),repeat=n):
            if set(kinds)!={'gamma','delta'}:continue
            for es in matchings([(a,i) for a in range(1,n+1) for i in range(3) if (a,i) not in ((1,0),(2,0))],False):
                u=Universe(capacity=10000,fuel=1000000)
                for k in kinds:u.new_agent(k)
                u.connect((1,0),(2,0))
                for a,b in es:u.connect(a,b)
                c['labeled']+=1
                if len(components(u))!=1:continue
                c['connected']+=1;k=canon(u)
                if k not in seen:seen.add(k);yield n,u
    print('enumeration',dict(c),flush=True)

def candidates(q):return [w for w in wires(q) if all(i and q.agents[a]=='delta' for a,i in w)]

def search(q,w,d,stats):
    # Only 8 mixed and 2 delta annihilations permitted. Track exact mark identity.
    # Canonicalize marked states by augmenting root traversal code with mark positions.
    from g064_recurrence import rooted
    targets={}
    for e in wires(d):
        for flip in (False,True):
            p,*_=lift(q,d,w,e,flip);targets.setdefault(canon(p),(e,flip))
    stats['target_incidences']+=2*len(wires(d));stats['distinct_targets']+=len(targets)
    visited=set();hits=[]
    def key(u,mark):
        if mark is None:return canon(u)
        # Marked edge has endpoints in same component. canonicalize that part
        # with mark included, retain other components independently.
        a,b=mark;code=[]
        for r in (a[0],b[0]):
            k,order=rooted(u,r);mp={x:i for i,x in enumerate(order)}
            code.append((k,edge(*[(mp[x],i) for x,i in mark])))
        other=set(u.agents)-set(order)
        return (min(code),canon(sub(u,other)) if other else ())
    def dfs(u,mark,m,a,trace):
        k=(m,a,mark is None,key(u,mark))
        if k in visited:stats['memo_hits']+=1;return
        visited.add(k);stats['states']+=1
        if mark is not None and (a==2 or any(not i or u.agents[x]!='delta' for x,i in mark)):
            stats['unclosable']+=1;return
        # A split cannot later merge. A component can disappear, so don't prune.
        if m==8 and a==2:
            stats['ledger_endpoints']+=1
            if mark is not None:return
            stats['closed_endpoints']+=1
            c=canon(u)
            if c in targets:
                e,f=targets[c];r=replay(q,d,w,e,trace,f);assert r['return_mapping'];hits.append(r)
            return
        for p in u.active_pairs():
            s,t=[u.agents[x] for x in p];mixed=s!=t
            if mixed and m==8 or not mixed and (s!='delta' or a==2):continue
            status,nw=transport(u,p,mark)
            if status=='invalid':stats['strand_rejections']+=1;continue
            v=clone(u);v.rewrite(*p);stats['native_steps']+=1
            if status=='closed' and mark is not None:stats['strand_closures']+=1
            dfs(v,nw,m+mixed,a+(not mixed),trace+[p])
    dfs(q,w,0,0,[]);return hits

def run():
    d=clone(load('g136_cores.json')['rows'][2]['min_state']);rng=random.Random(159010);stats=collections.defaultdict(collections.Counter);hits=[];seen=set();cases=[]
    for n,u in itertools.chain(roots4(),((n,random_root(rng,n)) for n in (6,8,10,12) for _ in range(60))):
        c=stats[str(n)];c['roots_proposed']+=1
        if len(components(u))!=1:continue
        k=canon(u)
        if k in seen:continue
        seen.add(k);c['roots_admitted']+=1;u.capacity=10000;u.fuel=1000000
        ws=candidates(u);c['roots_with_marks']+=bool(ws)
        for w in ws:
            c['marked_roots']+=1;old=c.copy();h=search(u,w,d,c);hits+=h
            cases.append(dict(n=n,root=u.state(),mark=w,stats=dict(c-old),hits=len(h)))
        if c['roots_admitted']%100==0:print(n,dict(c),flush=True)
    return dict(stats={k:dict(v) for k,v in stats.items()},cases=cases,hits=hits,ledger={'mixed':8,'delta_annihilation':2,'gamma_annihilation':0},seed=159010)
if __name__=='__main__':
    z=run();save('g159_search.json',z);print(z['stats'], 'hits',len(z['hits']),flush=True)
