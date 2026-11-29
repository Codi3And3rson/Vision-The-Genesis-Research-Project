"""Exhaustive two disjoint cross-switches on one fixed twelve-event control."""
from g128_search import *
from g128_ledger import period

def experiment():
    group,c=next(sources());u=clone(c['initial']);cc=nx.Graph();cc.add_nodes_from(u.agents);cc.add_edges_from((a[0],b[0]) for a,b in edges(u));comps=list(nx.connected_components(cc));assert len(comps)==2;ws=[[e for e in sorted(edges(u)) if e[0][0] in a] for a in comps];stats=Counter();hist=Counter();witnesses=[];seen=set();m={int(a):b for a,b in c['mapping'].items()}
    for aa in combinations(ws[0],2):
        for bb0 in combinations(ws[1],2):
            for bb in (bb0,bb0[::-1]):
                for orient in product((0,1),repeat=2):
                    stats['switches']+=1;v=clone(u)
                    for a,b in aa+bb:del v.wires[a];del v.wires[b]
                    for (a,b),(x,y),o in zip(aa,bb,orient):
                        if o:x,y=y,x
                        v.connect(a,x);v.connect(b,y)
                    if not connected(v):stats['disconnected']+=1;continue
                    initial=v.state();start=set(v.active_pairs());used=set();clean=not passive(v)[0]
                    for p in c['trace']:
                        p=tuple(sorted(p))
                        if p not in v.active_pairs():stats['blocked_trace']+=1;break
                        v.rewrite(*p);used.add(p);clean=clean and not passive(v)[0]
                    else:
                        stats['legal_trace']+=1
                        if not verify_mapping(clone(initial),v,m):stats['boundary_mismatch']+=1;continue
                        stats['exact_return']+=1
                        if not clean or not start<=used:stats['not_clean_or_fair']+=1;continue
                        key=canon(clone(initial))
                        if key in seen:continue
                        seen.add(key);w=dict(initial=initial,trace=c['trace'],mapping=m);z=certify(w,32);p=period(w);hist[len(z['cover']['entries']),p['R'],z['cover']['gain']]+=1;witnesses.append(dict(witness=w,certificate=z,ledger=p))
    return dict(stats=dict(stats),hist=[[*k,v] for k,v in sorted(hist.items())],control=c,wire_counts=list(map(len,ws)),witnesses=witnesses)
if __name__=='__main__':
    r=experiment();write('g128_coupling.json',r);print(r['stats'],r['hist'],flush=True)
