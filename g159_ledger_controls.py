"""Grow exact daughter species ledger after two transparent annihilations.
These controls do not return to their donor-bearing root.
"""
from g159_search import *
from g143_guard import same

def graft_pair(q,w):
    a,b=w;cut(q,a,b);x=q.new_agent('delta');y=q.new_agent('delta');q.connect((x,0),(y,0));q.connect((x,1),(y,1));q.connect((x,2),a);q.connect((y,2),b);return (x,y),edge((x,1),(y,1))

def embed(d,u):
    """Enumerate all embeddings of D with a single edge missing, requiring
    the two missing endpoints to have partners outside the donor subset."""
    hits=[]
    for e in wires(d):
        s=clone(d);cut(s,*e);a=min(s.agents);assert len(components(s))==1
        for b in u.agents:
            if s.agents[a]!=u.agents[b]:continue
            mp={a:b};used={b};todo=[a];ok=True
            while todo and ok:
                x=todo.pop();y=mp[x]
                for i in range(3):
                    z=s.wires.get((x,i))
                    if z is None:continue
                    t,j=z
                    if (y,i) not in u.wires:ok=False;break
                    v,k=u.wires[(y,i)]
                    if j!=k or s.agents[t]!=u.agents[v] or t in mp and mp[t]!=v or t not in mp and v in used:ok=False;break
                    if t not in mp:mp[t]=v;used.add(v);todo.append(t)
            if ok and all((mp[x],i) in u.wires and u.wires[(mp[x],i)][0] not in used for x,i in e):hits.append((e,mp))
    return hits

def run():
    D=clone(load('g136_cores.json')['rows'][2]['min_state']);lookup={(r['group'],r['id']):r['witness']['initial'] for r in load('g150_compartment.json')['rows']};rng=random.Random(159013);rows=[];stats=collections.Counter()
    for r in load('g154_renewal.json')['pumps']:
        q=clone(lookup[r['group'],r['id']]);q.capacity=10000;q.fuel=1000000
        w1,w2=rng.sample(wires(q),2);p,w=graft_pair(q,w1);p2,w2=graft_pair(q,w2);v=clone(q);trace=[p,p2];v.rewrite(*p);v.rewrite(*p2);orig=clone(lookup[r['group'],r['id']]);assert same(v,orig);mp={a:a for a in orig.agents}
        for pp in r['trace'][:8]:
            pn=tuple(mp[a] for a in pp);trace.append(pn);n=orig.next_id;m=v.next_id;assert orig.rewrite(*pp)==v.rewrite(*pn)=='gamma-delta';mp.update(zip(range(n,orig.next_id),range(m,v.next_id)))
        assert len(v.agents)==len(q.agents)+12 and collections.Counter(v.agents.values())-collections.Counter(q.agents.values())==collections.Counter(D.agents.values())
        assert len(components(v))==1;z=replay(q,D,w,rng.choice(wires(D)),trace);assert z['closure_step']==1 and z['return_mapping'] is None
        target=canon(v);matches=0
        for e in wires(D):
            for f in (False,True):
                p,*_=lift(q,D,w,e,f);matches+=canon(p)==target
        hits=embed(D,v);assert not matches
        stats.update(cases=1,closed_roots=(len(q.wires)==3*len(q.agents)),events=len(trace),target_comparisons=36,one_cut_embeddings=len(hits),projection_checks=z['checks'],exact_returns=matches,roots_with_embedding=bool(hits))
        z.update(group=r['group'],id=r['id'],smaller=q.state(),smaller_trace=trace,mark=w,initial=len(q.agents),grown=len(v.agents),delta_gamma=8,delta_delta=4,embedding_count=len(hits),target_comparisons=36)
        rows.append(z)
    return dict(stats=dict(stats),rows=rows)
if __name__=='__main__':
    z=run();save('g159_ledger_controls.json',z);print(z['stats'],flush=True)
