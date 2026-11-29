"""Phase-component balance, birth-flow isolation, and independently audited cuts."""
from g132_expand import *
from g119_period import maximum_ideal,all_ideals

def analyze(s,z):
    order=s['order'];M=order.count('M');g=nx.DiGraph();g.add_nodes_from(range(2*M));g.add_edges_from(z['edges']);cs=list(nx.strongly_connected_components(g));idx={v:i for i,c in enumerate(cs) for v in c};p={i for i,k in enumerate(order) if k=='M'};n=set(g)-p
    wg=[1 if k=='M' else -2 if k=='G' else 0 for k in order];wd=[1 if k=='M' else -2 if k=='D' else 0 for k in order];w=[a+b for a,b in zip(wg,wd)]
    mins=[-maximum_ideal(g,[-v for v in t])[0] for t in (wg,wd)]
    balances=[[sum(wg[i] for i in c),sum(wd[i] for i in c)] for c in cs];balanced=all(x==[0,0] for x in balances)
    _,b,death,lag,born,splice,term=endpoint_graph(s);cross=[(b[a],death[a]) for a in b if idx[b[a]]!=idx[death[a]]]
    if balanced:assert not cross and all(idx[a]==idx[b] for a,b in g.edges)
    if mins==[0,0]:assert (z['gain']==0)==balanced
    # Source components of the creation-only graph and their missing return coverage.
    mg=g.subgraph(p);src=[sorted(c) for c in nx.strongly_connected_components(mg) if not any(a not in c and b in c for a,b in mg.edges)]
    covered=set().union(*(set(x) for x in z['cover']['descendants'].values()));uncovered=p-covered
    assert all(a in uncovered for a,b in mg.edges if b in uncovered)
    sources=[c for c in src if set(c)<=uncovered]
    return dict(gain=z['gain'],covered_creation=len(covered),covered_ann=z['covered_ann'],species_min_ideal=mins,scc=[dict(phases=sorted(c),balance=v) for c,v in zip(cs,balances)],cross_births=len(cross),uncovered=sorted(uncovered),uncovered_sources=sources,balanced=balanced,edges=len(g.edges))

def experiment():
    stats=Counter();hist=Counter();rows=[];native=[];rng=random.Random(133003)
    for line in open('g133_search_rows.txt'):
        gain,C,A,*q=map(int,line.split());s=dict(order=['M']*8+['G']*4+['D']*4,g=q[:16],d=q[16:],delays=[],scaffold=[]);z=shape(s);assert z and (z['gain'],z['covered_creation'],z['covered_ann'])==(gain,C,A);a=analyze(s,z);stats['phase_graphs']+=1;stats['edge_checks']+=a['edges'];stats['negative_species_ideals']+=min(a['species_min_ideal'])<0;stats['birth_isolated_balanced']+=a['balanced'];hist[gain,C,A,len(a['uncovered_sources']),min(a['species_min_ideal'])]+=1;rows.append(dict(spec=s,result=z,analysis=a))
    for f in ('g132_realize.json','g132_refined_native.json','g132_adaptive_native.json'):
        for r in read(f)['rows']:
            if 'witness' not in r:continue
            s=r['spec'];z=shape(s);a=analyze(s,z);assert a['species_min_ideal']==[0,0];assert a['gain']>0 and a['uncovered_sources'];assert all_ideals(nx.DiGraph(z['edges']),[2 if x=='M' else -2 for x in s['order']])[-1][0]==a['gain'];stats['native_controls']+=1;native.append(dict(file=f,analysis=a))
    return dict(stats=dict(stats),hist=[[*k,v] for k,v in sorted(hist.items())],native=native,rows=rows)
if __name__=='__main__':
    z=experiment();write('g133_components.json',z);print(z['stats'],z['hist'],flush=True)
