"""Realize distinct phase-only endpoint shapes through native timing and rewrites."""
from g131_shapes import *
from g130_timing import run_order
from concurrent.futures import ProcessPoolExecutor

def select(rows):
    # Exact colored phase-graph isomorphism, with phase type and return-entry role.
    groups=[]
    for r in rows:
        z=r['result'];s=r['spec'];g=nx.DiGraph();g.add_nodes_from((i,dict(kind=k,entry=i in z['entries'])) for i,k in enumerate(s['order']));g.add_edges_from(z['edges'])
        if any(nx.is_isomorphic(g,h,node_match=lambda a,b:a==b) for h,_ in groups):continue
        groups.append((g,r))
    return [r for _,r in groups]

def experiment():
    src=read('g131_shapes.json')['rows'];groups=select(src);stats=Counter();results=[];tops=set();rng=random.Random(131001)
    # Prioritize complete annihilation ancestry, then best gain.
    groups.sort(key=lambda x:(-x['result']['covered_ann'],x['result']['gain']))
    print('distinct_graphs',len(groups),[(r['result']['covered_ann'],r['result']['gain']) for r in groups],flush=True)
    tasks=[]
    for i,r in enumerate(groups[:12]):
        s=r['spec'];orders=[s['order']];seen={tuple(s['order'])}
        while len(orders)<6:
            o=s['order'].copy();rng.shuffle(o)
            if tuple(o) not in seen:seen.add(tuple(o));orders.append(o)
        tasks.extend((i,s,o) for o in orders)
    with ProcessPoolExecutor(max_workers=4) as pool:
        for (i,s,o),z in zip(tasks,pool.map(run_order,[(s,o) for i,s,o in tasks],chunksize=1)):
            z['group']=i;stats['queries']+=1;stats['timing_'+str(z['status'])]+=1
            if 'native_status' in z:stats['native_'+z['native_status']]+=1
            if 'witness' in z:
                stats['witnesses']+=1;tops.add(repr(canon(clone(z['witness']['initial']))));stats['full_ancestry']+=len(z['lineage']['covered'])==6
            results.append(z);print(i,dict(stats),flush=True)
    stats['distinct_topologies']=len(tops);return dict(stats=dict(stats),groups=groups,rows=results)
if __name__=='__main__':
    z=experiment();write('g131_realize.json',z);print(z['stats'],flush=True)
