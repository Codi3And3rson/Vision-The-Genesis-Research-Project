"""Exact multi-entry phase-cut compression. No native modifications."""
from g125_gateway import *

def compressed(g,pos,neg):
    assert len(pos)==len(neg)
    entries=sorted({b for a,b in g.edges if a in neg and b in pos});mg=g.subgraph(pos)
    K={t:nx.ancestors(g,t)&neg for t in entries};B={t:nx.descendants(mg,t)|{t} for t in entries}
    # Each negative-to-positive path has a last entry, so ancestry is a union of rectangles.
    assert {(a,b) for a in neg for b in pos if nx.has_path(g,a,b)}==set().union(*(set(product(K[t],B[t])) for t in entries))
    vals=[]
    for mask in range(1<<len(entries)):
        chosen={t for i,t in enumerate(entries) if mask>>i&1}
        allowed=pos-set().union(*(B[t] for t in entries if t not in chosen))
        cost=set().union(*(K[t] for t in chosen))
        vals.append(dict(entries=sorted(chosen),allowed=sorted(allowed),paid=sorted(cost),gain=2*(len(allowed)-len(cost))))
    return dict(entries=entries,ancestors={t:sorted(K[t]) for t in entries},descendants={t:sorted(B[t]) for t in entries},gain=max(v['gain'] for v in vals),cuts=vals)

def check(g,p,n,brute=False):
    z=compressed(g,p,n);w=[2 if i in p else -2 for i in range(len(g))];gain,ideal=maximum_ideal(g,w);assert gain==z['gain']
    if brute:assert all_ideals(g,w)[-1][0]==gain
    return z

def experiment():
    rng=random.Random(127002);c=Counter();hist=Counter();ex={};p={0,1};n={2,3};arcs=[(i,j) for i in range(4) for j in range(4) if i!=j]
    def record(g,p,n,group,brute=False):
        z=check(g,p,n,brute);c[group]+=1;hist[group,len(z['entries']),z['gain']]+=1
        if len(z['entries'])==2 and z['gain']==0:ex.setdefault('two_entry_bounded',dict(edges=sorted(g.edges),result=z))
        if len(z['entries'])==2 and z['gain']>0 and set().union(*(set(x) for x in z['descendants'].values()))==p:ex.setdefault('full_cover_insufficient',dict(edges=sorted(g.edges),result=z))
    for mask in range(1<<len(arcs)):
        g=nx.DiGraph();g.add_nodes_from(range(4));g.add_edges_from((a,b) for i,(a,b) in enumerate(arcs) if mask>>i&1);record(g,p,n,'exhaustive_four',True)
    for T in (8,12,16):
        p=set(range(T//2));n=set(range(T))-p
        for i in range(200):
            g=nx.DiGraph();g.add_nodes_from(range(T));entry=set(rng.sample(sorted(p),2));g.add_edges_from((a,b) for a,b in product(range(T),repeat=2) if a!=b and (a not in n or b not in p or b in entry) and rng.random()<(.15 if i%2 else .35));record(g,p,n,'sampled_'+str(T),T<=8)
    return dict(stats=dict(c),hist=[[*k,v] for k,v in sorted(hist.items())],examples=ex)
if __name__=='__main__':
    r=experiment();write('g127_cover.json',r);print(r['stats'],flush=True)
