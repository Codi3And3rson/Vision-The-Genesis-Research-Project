"""Independent replay and overlap audit for G-203."""
from g203_research import *
from g202_audit import check_normalized, full_capacity, not_overlap
from functools import lru_cache

def ball(u,a,r):
    ids={a};layer={a}
    for _ in range(r):
        layer={u.wires[(x,p)][0] for x in layer for p in range(ARITY[u.agents[x]]+1) if (x,p) in u.wires}-ids;ids|=layer
    return ids

def packing(sets):
    # Exact maximum number of vertex-disjoint occurrences via maximum independent set.
    masks=[sum(1<<j for j,b in enumerate(sets) if a&b) for a in sets]
    @lru_cache(None)
    def solve(m):
        if not m:return ()
        i=max((j for j in range(len(sets)) if m>>j&1),key=lambda j:(m&masks[j]).bit_count());a=solve(m&~(1<<i));b=(i,)+solve(m&~masks[i]);return b if len(b)>len(a) else a
    ans=solve((1<<len(sets))-1);assert all(not sets[i]&sets[j] for i,j in combinations(ans,2));return list(ans),solve.cache_info().currsize

def check_branch(b):
    s=b['screen'];u=Universe.from_state(s['initial']);pos=0
    for _ in range(s['rounds']):
        ps=u.active_pairs();assert [list(p) for p in ps]==s['trace'][pos:pos+len(ps)]
        for p in ps:u.rewrite(*p);pos+=1
    assert pos==len(s['trace']) and u.state()==s['final']
    if b['status']=='extinct':assert not u.agents
    elif b['status']=='nonempty_normal':assert len(components(u))==1 and not u.active_pairs()
    elif b['status']=='renewing':
        r=b['recurrence'];v=Universe.from_state(r['initial']);assert mapping(u,v);pos=0
        for end in r['rounds']:
            ps=v.active_pairs();assert [list(p) for p in ps]==r['trace'][pos:end]
            for p in ps:v.rewrite(*p);assert len(components(v))==1
            pos=end
        assert v.state()==r['final'] and mapping(u,v) and not_overlap(r['initial'],v)
    return len(s['trace'])+(len(b['recurrence']['trace']) if b['recurrence'] else 0)

def run():
    z=read('g203_evidence.json');old=read('g202_evidence.json');st=Counter();packs=[];assert z['edges'][:z['initial_edges']]==old['edges'] and z['nodes'][:z['initial_nodes']]==old['nodes'] and z['normalized'][:z['initial_normalized']]==old['normalized'];seen={canon(ready(s)) for s in old['nodes']}
    for r in z['growth']:
        u=Universe.from_state(r['initial']);v=Universe.from_state(r['initial']);pos=0;assert snap(u)==r['snapshots'][0];best=max(r['runs'],key=lambda s:s['counts'][-1]) if r['runs'] else None
        for j,end in enumerate(r['rounds'],1):
            ps=u.active_pairs();assert [list(p) for p in ps]==r['trace'][pos:end]
            for p in ps:u.rewrite(*p);st['growth_steps']+=1
            for p in reversed(v.active_pairs()):v.rewrite(*p);st['reverse_steps']+=1
            assert snap(u)==r['snapshots'][j]==snap(v);pos=end;st['snapshots']+=1
            if best and j==best['round']:
                roots=[a for a in u.agents if repr(local(u,a,2))==best['motif']];assert len(roots)==best['counts'][-1];sets=[ball(u,a,2) for a in roots];p,n=packing(sets);packs.append(dict(root=r['root'],round=j,motif=best['motif'],occurrences=len(roots),disjoint=len(p),roots=roots,chosen=[roots[i] for i in p],search_nodes=n))
        assert u.state()==r['final'] and canon(u)==canon(v);st['growth_histories']+=1
    for r in z['variants']:
        P=ready(z['selected'][r['source']]['state']);e,f,flip=r['change'];v=switch(P,tuple(map(tuple,e)),tuple(map(tuple,f)),flip);u=Universe.from_state(r['initial']);assert v.state()==u.state();assert set(P.active_pairs())==set(u.active_pairs());assert species(P)==species(u);assert len(components(u))==1;assert (all(local(P,a,0)==local(u,a,0) for a in P.agents))==(r['group']=='motif_preserved');k=canon(u);assert k not in seen;seen.add(k)
        by={s['step']:s for s in r['splits']};pos=0
        for end in r['rounds']:
            ps=u.active_pairs();assert [list(p) for p in ps]==r['trace'][pos:end]
            for p in ps:
                u.rewrite(*p);pos+=1;st['variant_steps']+=1
                if pos in by:
                    sp=by[pos];cs=[canon(component(u,c)) for c in components(u)]
                    for c,b in zip(sp['children'],sp['branches']):assert canon(ready(c)) in cs and canon(ready(c))==canon(ready(z['branches'][b]['initial']))
        assert u.state()==r['final'];st['variants']+=1
    for b in z['branches']:st['branch_steps']+=check_branch(b);st['branches']+=1
    for e in z['edges'][z['initial_edges']:]:
        u=Universe.from_state(e['initial']);assert mapping(ready(z['nodes'][e['source']]),u)
        for p in e['trace']:u.rewrite(*p);st['edge_steps']+=1
        assert u.state()==e['final'];cs=components(u);ids=set(e['child_ids']);assert ids in cs and mapping(ready(z['nodes'][e['target']]),component(u,ids));assert {frozenset(c) for c in cs if c!=ids}=={frozenset(s['ids']) for s in e['side']}
        for s in e['side']:assert mapping(ready(z['certs'][s['cert']]['initial']),component(u,set(s['ids'])))
        st['edges']+=1
    for r in z['normalized'][z['initial_normalized']:]:st['normalized_steps']+=check_normalized(z,r);st['normalized']+=1
    for b in z['certs'][z['initial_certs']:]:st['side_steps']+=check_branch(b);st['side_certs']+=1
    proofs=[]
    for i in sorted(set(map(int,z['capacity']))-set(map(int,z['initial_capacity']))):
        r=full_capacity(z,i);proofs.append(r);st['capacity_steps']+=len(r['trace']);st['capacity_witnesses']+=1
    assert graph_metrics(len(z['nodes']),z['edges'])==z['final'];out=dict(stats=dict(st),packing=packs,capacity=proofs);dump('g203_audit.json',out);print(st,flush=True);print('packing',len(packs),sum(x['occurrences'] for x in packs),sum(x['disjoint'] for x in packs),max(x['disjoint'] for x in packs),flush=True);return out
if __name__=='__main__':run()
