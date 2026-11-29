"""Independent whole-universe controls for restricted waste connectors."""
from g202_research import *

def unpruned(s,target,depth):
    u=ready(s);key=canon(u);todo=deque([(u.state(),0)]);seen={key};hits=False;trials=0
    while todo:
        s,d=todo.popleft();u=Universe.from_state(s)
        if canon(u)==target:hits=True
        if d==depth:continue
        for p in u.active_pairs():
            v=Universe.from_state(s);v.rewrite(*p);trials+=1;k=canon(v)
            if k not in seen:seen.add(k);todo.append((v.state(),d+1))
    return hits,trials,len(seen)

def run():
    rows=[];bank=read('g192_evidence.json')['daughter_repairs']
    for b in bank:
        for waste in (False,True):
            rs=[x for x in b if x['waste']==waste][:4]
            for x in rs:
                g=Graph();s=g.intern(ready(x['initial']));t=g.intern(ready(x['final']));assert s!=t
                depth=len(x['trace']);hit,trials,n=unpruned(x['initial'],canon(ready(x['final'])),depth)
                assert hit
                r=waste_connect(g,s,[t],depth,10000,{})
                assert r['status']=='closed' and t in r['hits'];e=g.edges[r['hits'][t]]
                u=Universe.from_state(e['initial']);split=False
                for p in e['trace']:
                    u.rewrite(*p);split|=len(components(u))>1
                assert canon(u)==canon(ready(x['final']))
                if waste:assert split
                rows.append(dict(waste=waste,depth=depth,unpruned_trials=trials,unpruned_states=n,search=r,edge=e))
    # Independent comparison on small inherited roots: positive and negative
    # reachability to one chosen target at a strict two-interaction horizon.
    z=read('g201_evidence.json');neg=[]
    for i in z['roots'][::9]:
        g=Graph();s=g.intern(ready(z['nodes'][i]));t=g.intern(ready(z['nodes'][z['parents'][0]]));assert s!=t
        hit,trials,n=unpruned(g.nodes[s],canon(ready(g.nodes[t])),2);r=waste_connect(g,s,[t],2,10000,{})
        assert r['status']=='closed' and (t in r['hits'])==hit
        neg.append(dict(root=i,hit=hit,trials=trials,states=n,search=r))
    out=dict(positive=rows,additional=neg);dump('g202_controls.json',out);print('controls',len(rows),sum(r['waste'] for r in rows),len(neg),sum(r['unpruned_trials'] for r in rows)+sum(r['trials'] for r in neg),flush=True);return out
if __name__=='__main__':run()
