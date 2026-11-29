"""Permanent principal-dependency projection, independent of polarity.
A principal port either faces a principal (active root), an auxiliary
(parent), or is free. A chain ending free or in a dependency cycle is
permanently passive. Native kernel unchanged."""
from g110_audit import *

def passive(u):
    known={};cycles=[]
    for start in sorted(u.agents):
        if start in known:continue
        a=start;path=[];seen={}
        while True:
            if a in known:dead=known[a];break
            if a in seen:cycles.append(tuple(path[seen[a]:]));dead=True;break
            seen[a]=len(path);path.append(a);p=u.wires.get((a,0))
            if p is None:dead=True;break
            if p[1]==0:dead=False;break
            a=p[0]
        for b in path:known[b]=dead
    return {a for a,d in known.items() if d},cycles

def core_forest(u):
    f,_=passive(u);v=project(u,f);pairs=v.active_pairs();roots={a for p in pairs for a in p};sizes=Counter()
    for a in v.agents:
        b=a;seen=set()
        while b not in roots:
            assert b not in seen;seen.add(b);q=v.wires[b,0];assert q[1]!=0;b=q[0]
        sizes[b]+=1
    assert sum(sizes.values())==len(v.agents)
    # Every retained principal is occupied by a tree-parent or root partner.
    assert all((a,0) in v.wires for a in v.agents)
    # Principal-containing edges count N - number of active pairs.
    n=len(v.agents);p=len(pairs);assert sum(1 for x,y in v.wires.items() if x<y and (x[1]==0 or y[1]==0))==n-p
    # Auxiliary-only boundary endpoints: 3N - 2(N-P) = N+2P.
    slots=[(a,i) for a in v.agents for i in (1,2) if (a,i) not in v.wires or v.wires[a,i][1]!=0];assert len(slots)==n+2*p
    return v,f,sizes

def check(u,p):
    f,cy=passive(u);assert frozen(u)[0]<=f;v=clone(u);w=project(u,f);assert w.active_pairs()==u.active_pairs();assert not set(p)&f
    rule=v.rewrite(*p);assert w.rewrite(*p)==rule;z=project(v,f);assert (z.agents,z.wires,z.next_id)==(w.agents,w.wires,w.next_id)
    h,_=passive(v);assert f<=h;assert principal_free(v)>=principal_free(u);core_forest(v)
    return v,len(h-f)

def verification():
    c=Counter();ex={};rr=rows();allr=read('g110_classify.json')['rows']
    for r in rr:
        u=clone(r['initial']);v,f,sizes=core_forest(u);c['roots']+=1;c['original_agents']+=len(u.agents);c['core_agents']+=len(v.agents);c['initial_passive']+=bool(f);c['initial_passive_agents']+=len(f);c['initial_mixed_dependency_cycles']+=sum(len({u.agents[a] for a in cy})>1 for cy in passive(u)[1]);c['initial_frozen_agents']+=len(frozen(u)[0])
        if f and len(ex)<2:ex[str(len(ex))]=dict(initial=u.state(),passive=sorted(f),core=v.state())
        for p in u.active_pairs():
            w,n=check(u,p);c['initial_edges']+=1;c['new_passive_incidences']+=n
        v=clone(u)
        for p in r['pairs']:
            v,n=check(v,tuple(p));c['critical_rewrites']+=1;c['new_passive_incidences']+=n
        assert canon(v)==canon(clone(r['terminal']))
    for r in allr:
        v=clone(r['initial']);f,_=passive(v);w=project(v,f);path=[]
        # Replay the complete path in the original and its fixed projection.
        for p in r['pairs']:
            v,n=check(v,tuple(p));assert w.rewrite(*p) in ('gamma-gamma','delta-delta','gamma-delta');c['classification_rewrites']+=1;c['new_passive_incidences']+=n
        assert canon(v)==canon(clone(r['terminal']));z=project(v,f);assert w.agents==z.agents and w.wires==z.wires
        if r['status']=='terminal':assert not w.active_pairs() and not v.active_pairs();c['terminal']+=1
        elif r['status']=='flow_growth':
            cy=mixed_cycle(v);assert cy and mixed_cycle(w);c['flow_growth']+=1
            for _ in range(8):
                cy,p=cycle_step(v,cy);w.rewrite(*p);c['growth_rewrites']+=1;z=project(v,f);assert w.agents==z.agents and w.wires==z.wires
        else:raise AssertionError(r['status'])
    return dict(stats=dict(c),examples=ex)
if __name__=='__main__':
    r=verification();write('g110_passive.json',r);print(r['stats'],flush=True)
