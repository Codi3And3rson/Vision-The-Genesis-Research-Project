"""Exact finite bridge target search; no inverse operation is applied to live nets."""
from g188_research import *
from g164_research import inverse_ann
from itertools import product
from collections import deque

def bridge_targets(B,D):
    T=Universe(capacity=10000,fuel=1000000);bm=attach(T,B);dm=attach(T,D)
    def edges(ids):return [(a,b) for a,b in T.wires.items() if a<b and a[0] in ids]
    es,fs=edges(set(bm.values())),edges(set(dm.values())); targets={};count=0
    for sp,e,f,swap,x,y in product(('gamma','delta'),es,fs,(0,1),(0,1),(0,1)):
        e=e[::-1] if x else e;f=f[::-1] if y else f
        if swap:e,f=f,e
        v,p=inverse_ann(T,sp,e,f);assert len(components(v))==1
        w=Universe.from_state(v.state());w.rewrite(*p);assert w.agents==T.agents and w.wires==T.wires
        targets.setdefault(canon(v),(v.state(),list(p)));count+=1
    assert count==16*len(es)*len(fs)
    return targets,count

def search(B,D,depth=12,cap=1200):
    targets,count=bridge_targets(B,D); q=deque([(B.state(),[])]);seen={canon(B)};trials=0;omitted=0;hits=[];expanded=0
    while q:
        state,t=q.popleft();u=Universe.from_state(state);expanded+=1;k=canon(u)
        if k in targets:
            ref,p=targets[k];mp=mapping(Universe.from_state(ref),u);assert mp
            w=Universe.from_state(state);pair=[mp[a] for a in p];w.rewrite(*pair)
            assert canon(w)==tuple(sorted(canon(B)+canon(D)))
            hits.append(dict(trace=t+[pair],final=w.state(),bridge=state));break
        if len(t)==depth:continue
        for p in u.active_pairs():
            v=Universe.from_state(state);v.rewrite(*p);trials+=1
            # Once detached, components cannot reconnect; bridge must be connected.
            if len(components(v))!=1:continue
            if abs(len(v.agents)-(len(B.agents)+len(D.agents)+2))>2*(depth-len(t)-1):continue
            k=canon(v)
            if k in seen:continue
            if len(seen)>=cap:omitted+=1;continue
            seen.add(k);q.append((v.state(),t+[list(p)]))
    return dict(initial=B.state(),bridge_descriptions=count,unique_bridge_targets=len(targets),depth=depth,cap=cap,states=len(seen),expanded=expanded,trials=trials,omitted=omitted,hits=hits,complete=not omitted and not hits)

def run():
    s=read('g188_screen.json');D=Universe.from_state(read('g064_results.json')['witnesses'][0]['initial']);roots=[i for i,r in enumerate(s['rows']) if r['status'] in ('round_cap','population_cap') and len(r['initial']['agents'])==6];rng=random.Random(189001);indices=sorted(rng.sample(roots,24));rows=[]
    for i in indices:
        r=search(Universe.from_state(s['rows'][i]['initial']),D);r['index']=i;rows.append(r);print(i,r['states'],r['trials'],r['omitted'],len(r['hits']),flush=True)
    return dict(rows=rows,target=D.state(),seed=189001)
if __name__=='__main__':
    z=run();open('g189_synthesis.json','w').write(json.dumps(z,separators=(',',':'))+'\n')
