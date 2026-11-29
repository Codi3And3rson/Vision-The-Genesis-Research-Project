"""Phase-only endpoint-shape audit. No native topology or timing assumed."""
from g130_endpoints import *
from g127_cover import compressed
from itertools import combinations

def shape(spec):
    a=audit(spec);T=len(spec['order']);p={i for i,k in enumerate(spec['order']) if k=='M'};n=set(range(T))-p
    if a['stats']['phase_mismatch']:return None
    g=nx.DiGraph();g.add_nodes_from(range(T));lengths=[]
    for r in a['principal_paths']:
        t=r['start_event'][0];lengths.append((t,len(r['splices'])))
        for x,k in r['path']:g.add_edge(sorted(p)[x[1]//2],t)
        for x,k in (r['start_child'],r['end_child']):g.add_edge(sorted(p)[k//2],t)
        for x,k in r['splices']:g.add_edge(x,t)
    z=compressed(g,p,n);B=set().union(*(set(x) for x in z['descendants'].values()));K=set().union(*(set(x) for x in z['ancestors'].values()))
    return dict(gain=z['gain'],entries=z['entries'],covered_creation=len(B),covered_ann=len(K),lengths=sorted(lengths),cycles=[len(x['splices']) for x in a['closed_components']],edges=sorted(g.edges),cover=z)

def controls():
    rs=[]
    for row in read('g130_timing.json')['rows']:
        if 'witness' not in row:continue
        z=shape(row['spec']);actual={(a,b) for a,b,l in row['certificate']['phase_edges']};assert set(map(tuple,z['edges']))==actual,(z['edges'],actual);rs.append(z)
    return rs

def mutate():
    s=read('g130_universal.json')['spec'];moves=[(sp,i,j) for sp in ('g','d') for i,j in combinations(range(12),2)];seen=set();rows=[];hist=Counter();stats=Counter()
    def test(q,depth):
        k=tuple(q['g']+q['d']);
        if k in seen:return
        seen.add(k);stats[f'depth_{depth}']+=1;z=shape(q)
        if z is None:return
        stats['phase_valid']+=1;hist[len(z['entries']),z['gain'],z['covered_creation'],z['covered_ann']]+=1
        if len(z['entries'])==2:rows.append(dict(spec=q,result=z,depth=depth))
    def change(q,m):
        sp,i,j=m;q[sp][i],q[sp][j]=q[sp][j],q[sp][i]
    test(s,0)
    for i,m in enumerate(moves):
        q=deepcopy(s);change(q,m);test(q,1)
        for j in range(i+1,len(moves)):
            v=deepcopy(q);change(v,moves[j]);test(v,2)
    return dict(stats=dict(stats),hist=[[*k,v] for k,v in sorted(hist.items())],rows=rows)
if __name__=='__main__':
    c=controls();z=mutate();z['controls']=c;write('g131_shapes.json',z);print(z['stats'],z['hist'],flush=True)
