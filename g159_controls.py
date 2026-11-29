"""Exact strand checks against inherited controls and new productive-size controls."""
import json,random,collections
from pathlib import Path
from g159_strands import *
from g143_guard import same
from g159_search import load,save

def inherited():
    rows=[]
    for r in load('g158_bypass.json')['rows']:
        u=clone(r['initial']);q=clone(r['smaller']);D=clone(r['daughter']);O=set(r['donor_ids']);e,= [e for e in wires(D) if u.wires[e[0]]!=e[1]];w=edge(*(u.wires[x] for x in e));orig=w;closed=None;checks=0
        for j,p in enumerate(r['trace'],1):
            status,w=transport(q,p,w);assert status!='invalid';assert u.rewrite(*p)==q.rewrite(*p);assert q.state()==bypass(u,O,D).state();checks+=1
            if status=='live':assert edge(*(u.wires[x] for x in e))==w and q.wires[w[0]]==w[1]
            elif closed is None:closed=j;assert u.wires[e[0]]==e[1]
        assert closed and q.state()==r['final'];rows.append(dict(parent=r['parent'],mark=orig,donor_edge=e,closure_step=closed,steps=checks))
    return rows

def grow():
    D=clone(load('g136_cores.json')['rows'][2]['min_state']);rng=random.Random(159011);out=[]
    for r in load('g154_renewal.json')['pumps']:
        ref=next(x['witness']['initial'] for x in load('g150_compartment.json')['rows'] if x['group']==r['group'] and x['id']==r['id']);q=clone(ref);q.capacity=10000;q.fuel=1000000
        a,b=rng.choice(wires(q));cut(q,a,b);x=q.new_agent('delta');y=q.new_agent('delta');q.connect((x,0),(y,0));q.connect((x,1),(y,1));q.connect((x,2),a);q.connect((y,2),b)
        w=edge((x,1),(y,1));v=clone(q);trace=[(x,y)];v.rewrite(x,y);orig=clone(ref);assert same(v,orig);mp={a:a for a in orig.agents}
        for p in r['trace']:
            pn=tuple(mp[a] for a in p);trace.append(pn);n=orig.next_id;m=v.next_id;assert orig.rewrite(*p)==v.rewrite(*pn);mp.update(zip(range(n,orig.next_id),range(m,v.next_id)))
            if len(v.agents)==len(q.agents)+12:break
        if len(v.agents)!=len(q.agents)+12:continue
        e=rng.choice(wires(D));z=replay(q,D,w,e,trace);assert z['closure_step']==1 and z['return_mapping'] is None;assert len(components(clone(z['final'])))==2
        z.update(group=r['group'],id=r['id'],smaller=q.state(),smaller_trace=trace,mark=w,donor_edge=e,initial=len(q.agents),grown=len(v.agents));out.append(z)
    return out

def fixtures():
    # Native local independent check: place an inert donor across each possible
    # wire of a random closed graph, then compare whether the actual next event
    # preserves the lift, closes it or is blocked/mixes into the donor.
    from g159_search import random_root
    rng=random.Random(159012);D=clone(load('g136_cores.json')['rows'][2]['min_state']);stats=collections.Counter()
    for _ in range(256):
        q=random_root(rng,rng.choice((4,6,8,10)));q.capacity=10000;q.fuel=1000000;p=rng.choice(q.active_pairs());dedge=rng.choice(wires(D))
        for w in wires(q):
            u,mp,O,d=lift(q,D,w,dedge);rp=tuple(mp[x] for x in p);status,nw=transport(q,p,w);stats['checks']+=1;stats[status]+=1
            if rp not in u.active_pairs() and tuple(reversed(rp)) not in u.active_pairs():assert status=='invalid';stats['blocked']+=1;continue
            rule=u.rewrite(*rp);v=clone(q);v.rewrite(*p)
            if status=='invalid':assert rule=='gamma-delta';stats['mixed_traps']+=1;continue
            assert canon(bypass(u,O,d))==canon(v)
            if status=='closed':assert not any((a[0] in O)!=(b[0] in O) for a,b in wires(u))
            else:
                miss,=[e for e in wires(d) if u.wires[e[0]]!=e[1]]
                assert edge(*(u.wires[a] for a in miss))==edge(*[(mp[a],i) for a,i in nw]);assert nw in wires(v)
    return dict(stats)
if __name__=='__main__':
    z=dict(inherited=inherited(),growth=grow(),fixtures=fixtures());save('g159_controls.json',z);print('inherited',len(z['inherited']),sum(r['steps'] for r in z['inherited']),'growth',len(z['growth']),sum(r['checks'] for r in z['growth']),'fixtures',z['fixtures'],flush=True)
