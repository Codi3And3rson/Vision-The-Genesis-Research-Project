"""Independent native topology BFS (explicit budget, no causal frontier assumptions)."""
from g105_erasure import read,write,clone
from g106_flow import mixed_cycle,canon
from g110_passive import passive
from collections import Counter

def run(limit=1500):
    r=read('g134_realize.json')['rows'][0];u=clone(r['witness']['initial']);states=[u];seen={canon(u)};stats=Counter();peak=len(u.agents)
    for v in states:
        if stats['expanded']>=limit:break
        ps=v.active_pairs();assert ps;stats['expanded']+=1
        for p in ps:
            a=clone(v);a.rewrite(*p);stats['transitions']+=1;peak=max(peak,len(a.agents));assert len(a.agents)<=r['initial']+r['bound']['extra'];assert not mixed_cycle(a) and not passive(a)[0];key=canon(a)
            if key not in seen:seen.add(key);states.append(a)
    return dict(status='complete' if len(states)==stats['expanded'] else 'node_budget',stats=dict(stats),discovered=len(states),peak=peak,limit=limit)
if __name__=='__main__':
    z=run();write('g134_native_closure.json',z);print(z,flush=True)
