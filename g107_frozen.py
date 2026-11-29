"""Frozen monochrome flow cycles and annihilation-only growth screening."""
from g107_cycles import *
from genesis_kernel import Universe

def frozen(u):
    out,inc=directed(u);seen=set();cycles=[]
    for k in ('gamma','delta'):
        done=set()
        for a in sorted(u.agents):
            if u.agents[a]!=k or a in done:continue
            p=[];idx={};b=a
            while b is not None and u.agents[b]==k and b not in done:
                if b in idx:
                    c=tuple(p[idx[b]:]);cycles.append(c);seen.update(c);break
                idx[b]=len(p);p.append(b);es=out[b] if k=='gamma' else inc[b]
                b=(es[0][1][0] if k=='gamma' else es[0][0][0]) if es else None
            done.update(p)
    return seen,cycles

def project(u,ids):
    v=Universe(capacity=u.capacity,fuel=u.fuel,next_id=u.next_id,tick=u.tick,agents={a:k for a,k in u.agents.items() if a not in ids})
    for a,b in u.wires.items():
        if a<b and a[0] not in ids and b[0] not in ids:v.connect(a,b)
    v.validate();return v

def verify_step(u,p):
    f,_=frozen(u);v=clone(u);w=project(u,f);assert w.active_pairs()==u.active_pairs();cy=mixed_cycle(u)
    assert not set(p)&f;rule=v.rewrite(*p);assert w.rewrite(*p)==rule;z=project(v,f)
    assert z.agents==w.agents and z.wires==w.wires and z.next_id==w.next_id
    h,_=frozen(v);assert f<=h
    if cy:
        if rule!='gamma-delta':cycle_check(v,cy)
        else:assert mixed_cycle(v)
    return v,dict(frozen=bool(f),frozen_agents=len(f),new_frozen=len(h-f),cycle=bool(cy),ann_cycle=bool(cy) and rule!='gamma-delta')

def ann_normal(u):
    v=clone(u);ps=[];first=None
    while True:
        c=mixed_cycle(v)
        if c and first is None:first=len(ps)
        if first is not None:assert c
        pairs=[p for p in v.active_pairs() if v.agents[p[0]]==v.agents[p[1]]]
        if not pairs:return v,ps,first
        p=pairs[0];v.rewrite(*p);ps.append(p)

def ann_complete_check(u):
    # Exhaustive annihilation-only quotient (strictly decreases population).
    v=clone(u);q=[v];seen={canon(v)};ends=set();growth=False;c=Counter()
    for v in q:
        c['states']+=1;growth|=bool(mixed_cycle(v));ps=[p for p in v.active_pairs() if v.agents[p[0]]==v.agents[p[1]]]
        if not ps:ends.add(canon(v))
        for p in ps:
            w,st=verify_step(v,p);c['edges']+=1;c.update(st);k=canon(w)
            if k not in seen:seen.add(k);q.append(w)
    w,ps,first=ann_normal(u);assert ends=={canon(w)} and growth==bool(mixed_cycle(w))==(first is not None)
    c['graphs']=1;c['growth']=growth;c['saturation_steps']=len(ps);return c

def verification():
    from g106_macro import read
    c=Counter();full=Counter();examples=[]
    # use all inverse predecessors and independently generated survey seeds
    rows=read('g107_inverse.json')['rows']
    rows+=read('g107_target_results.json')['rows']
    for n in (6,8,10,12):rows+=read(f'g107_survey_{n}.json')['rows']
    for i,r in enumerate(rows):
        u=clone(r['initial']);c['records']+=1;f,_=frozen(u);c['initial_frozen']+=bool(f)
        for p in u.active_pairs():
            w,st=verify_step(u,p);c['initial_edges']+=1;c.update(st)
            if st['new_frozen'] and len(examples)<4:examples.append(dict(initial=u.state(),pair=p,terminal=w.state(),new=st['new_frozen']))
        # All annihilation-only options for stratified seeds (including mixed-active witness states below).
        if i%9==0:full.update(ann_complete_check(u))
        v=clone(u)
        for p in r.get('pairs',r.get('prefix',[])):
            v,st=verify_step(v,tuple(p));c['prefix_edges']+=1;c.update(st)
        if 'cycle' in r and r['cycle']:
            full.update(ann_complete_check(v));cy=r['cycle'];f,_=frozen(v)
            for _ in range(8):cy,p=cycle_step(v,cy);c['growth_replay']+=1;assert f<=frozen(v)[0]
    return dict(stats=dict(c),ann_saturation=dict(full),examples=examples)
if __name__=='__main__':
    r=verification();write('g107_frozen.json',r);print(r['stats'],r['ann_saturation'],flush=True)
