"""Exact lagged phase compensation, using integral min-cost flow and primal witness."""
from g119_period import *

def exact(g,weights):
    assert sum(weights)==0 and all(d['lag']>=0 for _,_,d in g.edges(data=True))
    gain,ideal=maximum_ideal(g,weights)
    if gain:return dict(status='unbounded',gain=gain,ideal=ideal)
    h=nx.DiGraph();h.add_nodes_from((i,{'demand':weights[i]}) for i in g)
    h.add_edges_from((a,b,{'weight':d['lag']}) for a,b,d in g.edges(data=True) if a!=b)
    cost,flow=nx.network_simplex(h)
    # Dual potential: forward inequalities and equality on every used arc.
    r=nx.DiGraph();r.add_nodes_from(g)
    def add(a,b,d):r.add_edge(a,b,weight=min(d,r.get_edge_data(a,b,{}).get('weight',d)))
    for a,b,d in g.edges(data=True):
        add(a,b,d['lag'])
        if a!=b and flow[a][b]:add(b,a,-d['lag'])
    source='source';r.add_edges_from((source,i,{'weight':0}) for i in g)
    c=nx.single_source_bellman_ford_path_length(r,source);offset=min(c[i] for i in g);c=[c[i]-offset for i in range(len(weights))]
    assert all(c[b]<=c[a]+d['lag'] for a,b,d in g.edges(data=True))
    assert sum(w*x for w,x in zip(weights,c))==cost
    assert cost<=bound_certificate(g,weights)['extra_population_bound']
    arcs=[[a,b,f,g[a][b]['lag']] for a in flow for b,f in flow[a].items() if f]
    return dict(status='bounded',gain=0,extra=cost,counts=c,flow=arcs,loose=bound_certificate(g,weights)['extra_population_bound'])

def construct(g,weights):
    # Abstract completion: match unmatched negative and positive units, then add direct lag-one obligations.
    h=nx.DiGraph();s='s';t='t';neg=[i for i,w in enumerate(weights) if w<0];pos=[i for i,w in enumerate(weights) if w>0];total=sum(weights[i] for i in pos)
    h.add_edges_from((s,i,{'capacity':-weights[i]}) for i in neg);h.add_edges_from((i,t,{'capacity':weights[i]}) for i in pos)
    h.add_edges_from((a,b,{'capacity':total}) for a in neg for b in pos if nx.has_path(g,a,b))
    value,f=nx.maximum_flow(h,s,t);gain,_=maximum_ideal(g,weights);assert total-value==gain
    a=[i for i in neg for _ in range(-weights[i]-f[s][i])];b=[i for i in pos for _ in range(weights[i]-f[i][t])];z=g.copy();added=[]
    for x,y in zip(a,b):
        if not z.has_edge(x,y):z.add_edge(x,y,lag=1);added.append([x,y,1])
    cert=exact(z,weights);assert cert['status']=='bounded'
    return dict(deficit=gain,added=added,certificate=cert)

def experiment():
    rng=random.Random(120001);stats=Counter();examples={};native=[]
    for row in read('g119_period.json')['rows']:
        w=row['transducer']['weights'];g=phase_graph(row['transducer']);z=exact(g,w);fix=construct(g,w);assert z['gain']==4;native.append(dict(original=z,abstract_completion=fix));stats['native_periods']+=1
    for n in (2,4,6,8,12,24):
        for k in range(100):
            w=[2]*(n//2)+[-2]*(n//2);rng.shuffle(w);g=nx.DiGraph();g.add_nodes_from(range(n))
            for a in g:
                for b in g:
                    if a!=b and rng.random()<(.12 if k%2 else .35):g.add_edge(a,b,lag=rng.randrange(0 if a<b else 1,5))
            z=exact(g,w);stats['abstract']+=1;stats[z['status']]+=1
            if n<=8:assert maximum_ideal(g,w)[0]==all_ideals(g,w)[-1][0];stats['ideal_checks']+=1
            if z['status']=='bounded':
                stats['strict_improvements']+=z['extra']<z['loose'];stats['exact_sum']+=z['extra'];stats['loose_sum']+=z['loose'];stats['flow_edges']+=len(z['flow'])
                if n<=4:
                    from itertools import product
                    # Exhaustive finite box containing the attained witness; global bound by dual.
                    B=max(4,max(z['counts']));peak=max(sum(a*b for a,b in zip(c,w)) for c in product(range(B+1),repeat=n) if all(c[b]<=c[a]+d['lag'] for a,b,d in g.edges(data=True)));assert peak==z['extra'];stats['enumerated_maxima']+=1
                if z['extra']<z['loose']:examples.setdefault('improved',dict(weights=w,edges=[[a,b,d['lag']] for a,b,d in g.edges(data=True)],result=z))
            else:
                fix=construct(g,w);stats['abstract_repairs']+=1;stats['added_arcs']+=len(fix['added']);examples.setdefault('repair',dict(weights=w,edges=[[a,b,d['lag']] for a,b,d in g.edges(data=True)],result=z,repair=fix))
    return dict(stats=dict(stats),native=native,examples=examples)
if __name__=='__main__':
    z=experiment();write('g120_compensation.json',z);print(z['stats'])
