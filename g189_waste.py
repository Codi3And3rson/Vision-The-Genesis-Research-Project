"""Waste-aware synthesis: exact shortest paths in a restricted trunk graph.
Any discarded branch must have an explicit extinction trace, replayed in the live graph.
"""
from g189_synthesis import *
from g189_research import segment
from heapq import heappush,heappop

def extinction(u,limit=8):
    v=Universe.from_state(u.state());t=[]
    for _ in range(limit):
        ps=v.active_pairs()
        if not ps:break
        p=ps[0];v.rewrite(*p);t.append(list(p))
    return t if not v.agents else None

def search_waste(B,D,depth=12,cap=200):
    rootkey=canon(B);target=tuple(sorted(rootkey+canon(D)));serial=0;queue=[(0,serial,B.state(),[])];best={rootkey:0};stats=collections.Counter();hits=[]
    while queue:
        cost,_,state,trace=heappop(queue);u=Universe.from_state(state);ck=canon(u)
        if cost!=best[ck]:continue
        stats['expanded']+=1
        if cost==depth:continue
        for p in u.active_pairs():
            v=Universe.from_state(state);v.rewrite(*p);stats['native_trials']+=1;path=trace+[list(p)];cs=components(v)
            if len(v.agents)==len(B.agents)+len(D.agents) and len(cs)==2 and canon(v)==target:
                hits.append(dict(trace=path,final=v.state()));return dict(initial=B.state(),depth=depth,cap=cap,stats=dict(stats),states=len(best),hits=hits,complete=False)
            variants=[]
            if len(cs)==1:variants=[(v,path)]
            elif len(cs)>1:
                for keep in cs:
                    w=Universe.from_state(v.state());tt=path.copy();ok=True
                    for ids in cs:
                        if ids==keep:continue
                        # The branch observer runs the identical native law using
                        # the same next_id; then that trace is applied to the live graph.
                        z=component(w,ids);t=extinction(z)
                        if t is None:ok=False;break
                        for pair in t:w.rewrite(*pair);tt.append(pair);stats['erasure_replays']+=1
                    if ok:
                        assert set(w.agents)==keep;variants.append((w,tt));stats['waste_contractions']+=1
            for w,t in variants:
                c=len(t)
                if c>depth:continue
                if len(w.agents)+2*(depth-c)<len(B.agents)+len(D.agents):continue
                k=canon(w)
                if c>=best.get(k,10**9):continue
                if k not in best and len(best)>=cap:stats['omitted']+=1;continue
                best[k]=c;serial+=1;heappush(queue,(c,serial,w.state(),t))
    return dict(initial=B.state(),depth=depth,cap=cap,stats=dict(stats),states=len(best),hits=hits,complete=not stats['omitted'])

def controls():
    D=Universe.from_state(read('g064_results.json')['witnesses'][0]['initial']);targets,descriptions=bridge_targets(D,D);k=next(iter(targets));state,p=targets[k];v=Universe.from_state(state);v.rewrite(*p);assert len(components(v))==2 and all(mapping(D,component(v,c)) for c in components(v));ref=read('g064_results.json')['witnesses'][0];trace=[p];outs=[]
    for ids in components(v):
        start=set(ids);b=component(v,ids);mp=mapping(D,b);assert mp;u=Universe.from_state(D.state())
        for x,y in ref['pairs']:
            a=v.next_id;c=u.next_id;r=u.rewrite(x,y);pair=[mp[x],mp[y]];assert v.rewrite(*pair)==r;trace.append(pair);mp.update(zip(range(c,u.next_id),range(a,v.next_id)))
        end={mp[x] for x in u.agents};assert not start&end and mapping(D,component(v,end));outs.append(sorted(end))
    assert len(components(v))==2
    # Separate control: exact return with vanishing sibling from G185.
    e=read('g185_closure.json')['emitters'][0];root=Universe.from_state(e['initial']);z=Universe.from_state(e['initial']);t=e['trace'][:3]
    for p in t:z.rewrite(*p)
    cs=components(z);pids=next(ids for ids in cs if mapping(root,component(z,ids)));w=next(ids for ids in cs if ids!=pids);wt=extinction(component(z,w));assert wt is not None
    for p in wt:z.rewrite(*p)
    assert mapping(root,z)
    return dict(viable_split=dict(initial=state,trace=trace,final=v.state(),outputs=outs,bridge_descriptions=descriptions,unique_targets=len(targets)),transient_return=dict(initial=e['initial'],trace=t+wt,final=z.state(),erasure_steps=len(wt)))

def run():
    s=read('g188_screen.json');prev=read('g189_synthesis.json');D=Universe.from_state(prev['target']);indices=[r['index'] for r in prev['rows']];rng=random.Random(189002);pool=[i for i,r in enumerate(s['rows']) if r['status'] in ('round_cap','population_cap') and i not in indices];indices+=rng.sample(pool,24);rows=[]
    for i in indices:
        z=search_waste(Universe.from_state(s['rows'][i]['initial']),D);z['index']=i;rows.append(z);open('g189_waste_partial.json','w').write(json.dumps(dict(rows=rows,target=D.state(),seed=189002),separators=(',',':'))+'\n');print(i,z['states'],z['stats'],len(z['hits']),flush=True)
    return dict(rows=rows,controls=controls(),target=D.state(),seed=189002)
if __name__=='__main__':
    z=run();open('g189_waste.json','w').write(json.dumps(z,separators=(',',':'))+'\n')
