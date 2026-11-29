"""Single-entry compensation theorem, independently checked by ideal enumeration."""
from g125_shared import *
from g119_period import maximum_ideal,all_ideals

def gateway(g,pos,neg):
    """When all A->M arcs target one phase, reachability factorizes.
    Return exact gain for equal numbers of +/-2 phases."""
    assert len(pos)==len(neg);targets={b for a,b in g.edges() if a in neg and b in pos}
    assert len(targets)<=1
    if not targets:return dict(target=None,ancestors=[],descendants=[],gain=2*len(pos))
    t=next(iter(targets));a=nx.ancestors(g,t)&neg;b=nx.descendants(g.subgraph(pos),t)|{t}
    return dict(target=t,ancestors=sorted(a),descendants=sorted(b),gain=2*(len(pos)-min(len(a),len(b))))

def check(g,p,n):
    z=gateway(g,p,n);a,b=set(z['ancestors']),set(z['descendants']);assert {(i,j) for i in n for j in p if nx.has_path(g,i,j)}==set(product(a,b))
    weights=[2 if i in p else -2 for i in range(len(g))];v,ideal=maximum_ideal(g,weights);assert v==z['gain'];return z

def experiment():
    c=Counter();hist=Counter();example={};p={0,1};n={2,3};arcs=[(i,j) for i in range(4) for j in range(4) if i!=j]
    for mask in range(1<<len(arcs)):
        g=nx.DiGraph();g.add_nodes_from(range(4));g.add_edges_from((i,j,{'lag':int(i>=j)}) for k,(i,j) in enumerate(arcs) if mask>>k&1)
        if len({j for i,j in g.edges() if i in n and j in p})>1:continue
        z=check(g,p,n);w=[2,2,-2,-2];assert z['gain']==all_ideals(g,w)[-1][0];c['exhaustive_four_phase']+=1;hist[z['gain']]+=1
        if z['gain']==0:example.setdefault('bounded',dict(edges=sorted(g.edges()),result=z))
    rng=random.Random(125001)
    for T in (8,12):
        p=set(range(T//2));n=set(range(T))-p
        for k in range(150):
            g=nx.DiGraph();g.add_nodes_from(range(T));t=rng.randrange(T//2)
            for i,j in product(range(T),repeat=2):
                if i==j or (i in n and j in p and j!=t):continue
                if rng.random()<(.2 if k%2 else .5):g.add_edge(i,j,lag=int(i>=j))
            z=check(g,p,n);c['sampled_'+str(T)]+=1;hist[z['gain']]+=1
    return dict(stats=dict(c),gain_hist=dict(sorted(hist.items())),examples=example)

if __name__=='__main__':
    r=experiment();write('g125_gateway.json',r);print(r['stats'],r['gain_hist'])
