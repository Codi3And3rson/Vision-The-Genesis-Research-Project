"""Independent finite boundary-wire routing observer and lifetime causality checks."""
from g123_routing import *

def wire_flow(t):
    W=len(t['wires']);T=len(t['weights']);g=nx.DiGraph();g.add_nodes_from(('wire',i) for i in range(W));g.add_nodes_from(('event',j) for j in range(T))
    for i,ps in enumerate(t['boundary']):
        for p in ps:
            if p<0:g.add_edge(('wire',-p-1),('wire',i))
    for i,ps in enumerate(t['parents']):
        for p in ps:
            if p<0:g.add_edge(('wire',-p-1),('event',i))
    # A prior wire has at most one fate: move/merge, be consumed, or disappear.
    assert all(g.out_degree(('wire',i))<=1 for i in range(W))
    cyc=list(nx.simple_cycles(g));assert all(all(g.out_degree(v)==1 and v[0]=='wire' for v in c) for c in cyc)
    h=nx.DiGraph();h.add_nodes_from(range(T))
    # Direct phase sources follow the unique forward wire fate until an event sink or a loop/dead end.
    def route(p,root):
        seen=set();x=root
        while x not in seen:
            if x[0]=='event':h.add_edge(p,x[1]);return
            seen.add(x);y=list(g.successors(x))
            if not y:return
            x=y[0]
    for i,ps in enumerate(t['boundary']):
        for p in ps:
            if p>=0:route(p,('wire',i))
    for i,ps in enumerate(t['parents']):
        for p in ps:
            if p>=0:h.add_edge(p,i)
    ref=phase_graph(t);assert set(h.edges())==set(ref.edges())
    return dict(wires=W,transport_edges=g.number_of_edges(),cycles=len(cyc),cycle_wires=sum(map(len,cyc)),terminal_consumed=sum(g.in_degree(('event',j)) for j in range(T)),phase_edges=sorted(h.edges()))

def experiment():
    rows=[];stats=Counter();data=read('g122_lineage.json')['rows']
    # Fixed-bijection inherited traces plus all 40 G-122 neighborhood witnesses.
    for r in read('g122_near.json')['rows']:
        if r.get('unrestricted')=='sat':data.append(extract(r['unrestricted_witness']))
    for i,r in enumerate(data):
        u=clone(r['initial']);m={int(a):b for a,b in r['mapping'].items()};t=fixed_transducer(u,r['trace'],m);z=wire_flow(t);g=phase_graph(t)
        for l in r['lineages']:
            # The newborn principal wire must remain connected until its consumption;
            # its birth tag travels with it. This yields a direct phase dependency.
            a,b=l['birth'],l['death'];assert g.has_edge(a,b) and g[a][b]['lag']<=l['lag']
            stats['birth_lag_equal']+=g[a][b]['lag']==l['lag']
        neg=[j for j,w in enumerate(t['weights']) if w<0];pos=[j for j,w in enumerate(t['weights']) if w>0];returns=[(a,b) for a in neg for b in pos if nx.has_path(g,a,b)];gain=exact(g,t['weights'])['gain'];assert not returns or gain>=0
        stats['roots']+=1;stats['birth_routes']+=len(r['lineages']);stats['phase_edges']+=len(z['phase_edges']);stats['wire_slots']+=z['wires'];stats['transport_edges']+=z['transport_edges'];stats['wire_cycles']+=z['cycles'];stats['cycle_wires']+=z['cycle_wires'];stats['return_pairs']+=len(returns);stats['no_return_roots']+=not returns
        rows.append(dict(index=i,**z,birth_routes=len(r['lineages']),return_pairs=returns,gain=gain))
    return dict(stats=dict(stats),rows=rows)
if __name__=='__main__':
    r=experiment();write('g123_flow.json',r);print(r['stats'])
