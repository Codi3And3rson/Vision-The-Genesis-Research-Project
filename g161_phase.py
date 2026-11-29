"""Exact topology-quotiented reachability of the compact core, bounded by
explicit state budget. Every edge is a native rewrite, canonicalization only.
"""
from g161_search import *
from collections import deque

def explore(row,cap=12000):
    u=clone(row['min_state']);u.capacity=10000;u.fuel=1000000
    k=canon(u);seen={k:(u.state(),None,None)};queue=deque([k]);hist=collections.Counter();counts=collections.Counter();minimum=maximum=phi(u);lo=hi=k;depth={k:0}
    while queue:
        k=queue.popleft();v=clone(seen[k][0]);p=phi(v);hist[(len(v.agents),p)]+=1;counts['expanded']+=1
        if p<minimum:minimum=p;lo=k
        if p>maximum:maximum=p;hi=k
        assert row['minimum']<=len(v.agents)<=row['maximum'];assert v.active_pairs()
        for pair in v.active_pairs():
            w=clone(v);w.rewrite(*pair);counts['edges']+=1;z=canon(w)
            if z in seen:counts['known_edges']+=1;continue
            if len(seen)>=cap:counts['omitted_edges']+=1;continue
            seen[z]=(w.state(),k,pair);depth[z]=depth[k]+1;queue.append(z)
        if counts['expanded']%2000==0:print(row['id'],counts['expanded'],len(seen),minimum,maximum,flush=True)
    def witness(k):
        state=seen[k][0];tr=[]
        while seen[k][1] is not None:
            _,j,p=seen[k];tr.append(p);k=j
        return dict(state=state,trace=tr[::-1],phi=phi(clone(state)))
    return dict(id=row['id'],counts=dict(counts),complete=not counts['omitted_edges'],states=len(seen),minimum=minimum,maximum=maximum,hist=[[n,p,v] for (n,p),v in sorted(hist.items())],min_witness=witness(lo),max_witness=witness(hi),cap=cap)
if __name__=='__main__':
    r=load('g136_cores.json')['rows'][2];z=explore(r,5000);save('g161_phase.json',z);print({k:v for k,v in z.items() if k not in ('hist','min_witness','max_witness')},flush=True)
