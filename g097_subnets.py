"""Lift inherited small-net negative certificates into larger contexts."""
from g097_synthesis import *
from g096_closure import audit as small_audit
from g095_cycle_growth import round_step
from g064_recurrence import verify_mapping

def small_catalog():
    d={}
    for n in (2,3,4):
        for r in load(f'g096_search_{n}.json')['rows']:
            if r['status'] in ('growth','overflow'):d[canon(Universe.from_state(r['initial']))]=r
    pumps={}
    for f in ('g096_small_pumps.json','g096_small_refined.json'):
        for r in load(f)['rows']:
            if r['status']=='pump':pumps[canon(Universe.from_state(r['initial']))]=r
    assert len(d)==6365 and len(pumps)==1808
    return d,pumps
SMALL,PUMPS=small_catalog()

def connected_patches(u,maximum=4):
    adj={a:set() for a in u.agents}
    for (a,p),(b,q) in u.wires.items():
        if a!=b:adj[a].add(b)
    current={frozenset(p) for p in u.active_pairs() if {u.agents[x] for x in p}=={'gamma','delta'}}
    for n in range(2,maximum+1):
        for ids in sorted(current,key=lambda a:tuple(sorted(a))):yield ids
        current={s|{a} for s in current for a in set().union(*(adj[x] for x in s))-s}

def find_small(u):
    for ids in connected_patches(u):
        p=induced(u,ids);k=canon(p)
        if k in SMALL:return p,k

def lift(u,patch,pairs,m):
    """Verify every local step and its induced embedding in the actual context."""
    p=Universe.from_state(patch);m=dict(m);outside=set(u.agents)-set(m.values());log=[]
    assert verify_mapping(p,induced(u,set(m.values())),m)
    for a,b in pairs:
        old=set(p.agents);b0=p.next_id;v0=u.next_id
        p.rewrite(a,b);log.append(native_step(u,tuple(sorted((m[a],m[b])))))
        for x in old-set(p.agents):del m[x]
        m.update({x:v0+x-b0 for x in range(b0,p.next_id)})
        assert outside<=set(u.agents)
        assert verify_mapping(p,induced(u,set(m.values())),m)
    return p,m,log

def certificate(u,p,key,rounds=4):
    r=SMALL[key];local=Universe.from_state(r['initial']);m=embedding(local,p);assert m
    # Ensure inherited small witness can run with enough resources.
    u.capacity=512;u.fuel=1000000
    if r['status']=='growth':
        x=small_audit(r['initial'],bound=24,limit=1500,cache={},trace=True);assert x['status']=='growth'
        seq=[z['pair'] for z in x['trace']]
        local.capacity=128;local.fuel=1000000
        l,m,log=lift(u,local.state(),seq,m);cy=directed_cycle(l);assert cy
        c=[tuple(m[a] if j in (0,1,3,4) else a for j,a in enumerate(row)) for row in cy]
        inc=2*len(c);logs=[];base=len(u.agents)
        for _ in range(rounds):c,tr=round_step(u,c);logs+=tr
        assert len(u.agents)==base+inc*rounds
        return dict(kind='small_directed',local=local.state(),local_pairs=seq,context_prefix=log,increment=inc,rounds=rounds,growth_trace=logs,terminal=u.state())
    w=PUMPS[key];local=Universe.from_state(w['initial']);local.capacity=128;local.fuel=1000000
    m=embedding(local,p);assert m
    seq=[z['pair'] for z in w['prefix']];l,m,log=lift(u,local.state(),seq,m)
    patch=Universe.from_state(w['patch']);mp={a:m[a] for a in patch.agents};assert verify_mapping(patch,induced(u,set(mp.values())),mp)
    rr=replay(u,w['patch'],w['pairs'],rounds,mp)
    return dict(kind='small_pump',local=local.state(),local_pairs=seq,context_prefix=log,**rr)

def run():
    rows=[];counts=Counter();checks=0
    for r in load('g097_refinement.json')['rows']:
        if r['status']!='unresolved':continue
        hit=None;prefix=None;at=None;start=r['initial']
        for w in r['walks']:
            v=Universe.from_state(start);v.capacity=512;v.fuel=1000000;ps=[]
            for q in [None]+w['prefix'][:24]:
                if q is not None:v.rewrite(*q);ps.append(q)
                checks+=1;hit=find_small(v)
                if hit:prefix=ps;at=v.state();break
            if hit:break
        if hit:
            p,k=hit;proof=certificate(v,p,k);rows.append(dict(initial=start,meta=r['meta'],status='small_subnet_growth',prefix=prefix,context=at,subnet=p.state(),proof=proof))
            counts['small_subnet_growth']+=1
        else:rows.append(dict(initial=start,meta=r['meta'],status='unresolved'));counts['unresolved']+=1
    return dict(counts=dict(counts),context_checks=checks,rows=rows)
if __name__=='__main__':save('g097_subnet_results.json',run())
