"""Test exact permanent-scaffold elimination on native periodic controls."""
from g122_lineage import *
from collections import deque

def compare(cert,limit=96,bound=20):
    a=clone(cert['initial']);z=strip(cert);b=clone(z['initial']);p=set(z['removed']);assert p
    # Explore coupled reachable prefixes, with exact labelled correspondence at each transition.
    q=deque([(a,b)]);seen={canon(b)};c=Counter();peak=len(a.agents)
    while q and c['expanded']<limit:
        u,v=q.popleft();c['expanded']+=1;assert u.active_pairs()==v.active_pairs();assert not any(set(x)&p for x in u.active_pairs())
        for pair in u.active_pairs():
            x,y=clone(u),clone(v);x.rewrite(*pair);y.rewrite(*pair);w=project(x,p);assert w.agents==y.agents and w.wires==y.wires and w.next_id==y.next_id;assert len(x.agents)-len(y.agents)==len(p);c['edges']+=1;peak=max(peak,len(x.agents))
            k=canon(y)
            if len(x.agents)>bound:c['bound_exits']+=1;continue
            if k not in seen:seen.add(k);q.append((x,y))
    return dict(stats=dict(c),remaining=len(q),discovered=len(seen),peak=peak,removed=len(p))

def experiment():
    rows=[];stats=Counter();s=Solver()
    for i,cert in enumerate(originals()):
        u=clone(cert['initial']);base=repeat_cert(cert,1);v=clone(u)
        for p in base['trace']:v.rewrite(*p)
        # Permanently surviving inert scaffolds have an internal principal-to-auxiliary self wire.
        # Connect to a free auxiliary only if the fixed period returns that free port to itself.
        m={int(a):b for a,b in base["mapping"].items()}
        for size in (1,3):
            a=clone(u);sc=[]
            for k in range(size):
                x=a.new_agent('gamma' if k%2==0 else 'delta');a.connect((x,0),(x,1));sc.append(x)
            # Same numeric birth IDs now shifted by size. Lift original trace and mapping.
            b=clone(a);ids={x:x for x in u.agents};trace=[];r=clone(u)
            for pair in base['trace']:
                q=tuple(sorted(ids[x] for x in pair));n=b.next_id;nr=r.next_id;r.rewrite(*pair);b.rewrite(*q);ids.update(zip(range(nr,r.next_id),range(n,b.next_id)));trace.append(list(q))
            mp={**{x:ids[y] for x,y in m.items()},**{x:x for x in sc}};assert verify_mapping(a,b,mp)
            x=dict(initial=a.state(),trace=trace,mapping=mp);reduced=strip(x);assert canon(clone(reduced['initial']))==canon(u);c=compare(x,limit=24,bound=max(12,len(a.agents)+6));stats['inert_controls']+=1;stats.update(c['stats']);rows.append(dict(kind='inert',index=i,certificate=x,reduced=reduced,comparison=c))
    # Ask the native equations whether a fixed occupied-principal scaffold can be attached to a known four-event lifetime template.
    for i,r in enumerate(read('g121_slots.json')['rows']):
        if r['unrestricted']!='sat':continue
        for kind in ('gamma','delta'):
            spec=dict(order=r['order'],g=r['g'],d=r['d'],delays=[],scaffold=[kind]);st,ev,m=build(spec);status,model=s.run(*encode(st,ev,m,False),timeout=1800);stats['fixed_'+status]+=1;row=dict(kind='fixed',base=i,spec=spec,status=status)
            if status=='sat':
                u=Universe(capacity=8192,fuel=1000000);u.agents=st[0].copy();u.next_id=max(u.agents)+1
                for x,y in combinations(ports(u.agents),2):
                    if edge(0,x,y) in model:u.connect(x,y)
                v=clone(u);trace=[]
                for p,birth in ev:
                    v.rewrite(*p);trace.append(list(sorted(p)))
                assert verify_mapping(u,v,m);assert set(u.active_pairs())<=set(map(tuple,trace));cert=dict(initial=u.state(),trace=trace,mapping=m);red=strip(cert);assert len(red['removed'])==1;assert mixed_cycle(clone(red['initial']));c=compare(cert,limit=24,bound=14);stats['fixed_replayed']+=1;stats.update(c['stats']);stats['fixed_active_core']+=not bool(set(red['removed'])&passive(u)[0]);row.update(certificate=cert,reduced=red,comparison=c)
            rows.append(row)
    return dict(stats=dict(stats),rows=rows)
if __name__=='__main__':
    z=experiment();write('g122_scaffold.json',z);print(z['stats'],flush=True)
