"""Native replay and exact topology checks for G-189; optional search regeneration."""
from g189_research import *
from g189_synthesis import search,bridge_targets
from g189_waste import search_waste,controls

def demo(full=False):
    z=read('g189_branches.json');s=read('g188_screen.json');ns=z['nodes'];stats=collections.Counter();seen=set()
    for i,n in enumerate(ns):
        u=Universe.from_state(n['initial']);k=canon(u);assert k not in seen;seen.add(k);assert key(u)==n['key']
        if n['status']=='node_cap':continue
        for p in n['trace']:u.rewrite(*p);stats['branch_replay_steps']+=1
        assert u.state()==n['final'];cs=components(u)
        if n['status']=='split':
            assert len(cs)==len(n['children'])>=2
            assert sorted(canon(component(u,c)) for c in cs)==sorted(canon(Universe.from_state(ns[j]['initial'])) for j in n['children']);stats['split_certificates']+=1
        if n['status']=='extinct':assert not u.agents
        if n['status']=='normal':assert u.agents and not u.active_pairs()
        if n['status']=='cycle':
            b=Universe.from_state(n['initial'])
            for p in n['trace'][:n['cycle_start']]:b.rewrite(*p)
            assert canon(b)==canon(u)
        stats['branch_certificates']+=1
        if full:assert all(segment(n['initial'],z['roundcap'],z['popcap'])[a]==n[a] for a in ('trace','final','status','cycle_start','rounds','peak'))
    for r in z['roots']:
        u=Universe.from_state(s['rows'][r['index']]['final']);assert sorted(canon(component(u,c)) for c in components(u))==sorted(canon(Universe.from_state(ns[j]['initial'])) for j in r['parts']);stats['root_factorizations']+=1
    assert classify_graph(z)==z['classification'];bounds=z['classification']['bounds'];assert not z['classification']['split_cycle_nodes'];assert all(any(bounds[j]==[0,0] for j in n['children']) for n in ns if n['status']=='split')
    a=read('g189_synthesis.json');b=read('g189_waste.json');D=Universe.from_state(a['target']);assert a['target']==b['target'];assert controls()==b['controls']
    for r in a['rows']:
        x=search(Universe.from_state(r['initial']),D,r['depth'],r['cap']);assert x=={k:v for k,v in r.items() if k!='index'};stats['bridge_searches']+=1;stats['bridge_descriptions']+=x['bridge_descriptions']
    for r in b['rows']:
        if full or r is b['rows'][0] or r is b['rows'][-1]:
            x=search_waste(Universe.from_state(r['initial']),D,r['depth'],r['cap']);assert x=={k:v for k,v in r.items() if k!='index'};stats['waste_searches']+=1
    return dict(checks=dict(stats),branch_status=dict(collections.Counter(n['status'] for n in ns)),roots_with_positive_lower=sum(x['lower']>0 for x in z['classification']['roots']),finite_capacity_certificates=sum(x['upper'] is not None for x in z['classification']['roots']),exact_reproduction=False)
if __name__=='__main__':
    import sys
    print(json.dumps(demo('--full' in sys.argv),indent=2))
