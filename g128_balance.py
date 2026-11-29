"""Constructive disjoint compensation partitions on mandatory lifetime edges."""
from g128_search import *
from g127_cover import compressed
from math import comb

def mandatory(spec):
    h=handshake(spec);mp=[r['phase'] for r in h['rows']];g=nx.DiGraph();g.add_nodes_from(mp)
    for r in h['rows']:
        j=r['phase'];g.add_edges_from((mp[s[1]//2],j) for s in r['consumed'])
        if r['clean']:g.add_edge(r['grandparents'][0][0],j)
    ts=h['requires_return'];B={t:nx.descendants(g,t)|{t} for t in ts};return g,ts,B

def partition_count(M,B1,B2):
    assert len(B1|B2)==M
    e1=len(B1-B2);e2=len(B2-B1);lo=max(1,e1);hi=M-max(1,e2)
    return sum(comb(M,k) for k in range(lo,hi+1)),(e1,e2,len(B1&B2))

def experiment():
    c=read('g128_catalogue.json');stats=Counter();hist=Counter();examples={};rows=[];rng=random.Random(128004)
    for row in c['rows']:
        s=row['spec'];g,ts,B=mandatory(s);assert len(ts)==2
        assert set().union(*B.values())==set(row['cover']['reachable'])
        stats['two_entry_templates']+=1
        if row['cover']['uncovered']:continue
        pos=set(g);neg=sorted(set(range(12))-pos);t,u=ts;a,b=B[t],B[u];count,shape=partition_count(6,a,b);hist[shape,count]+=1;stats['full_cover']+=1;stats['disjoint_allocations']+=count
        valid=[]
        for mask in range(1,63):
            K={n for i,n in enumerate(neg) if mask>>i&1};L=set(neg)-K
            if len(K)>=shape[0] and len(L)>=shape[1]:valid.append((K,L))
        assert len(valid)==count
        # Verify one concrete disjoint allocation per template via independent max-cut,
        # and test a random additional mandatory graph augmentation.
        K,L=rng.choice(valid);f=g.copy();f.add_nodes_from(neg);f.add_edges_from((n,t) for n in K);f.add_edges_from((n,u) for n in L);w=[2 if i in pos else -2 for i in range(12)];gain,_=maximum_ideal(f,w);assert gain==0;stats['cut_checks']+=1
        for i in range(3):
            for x,y in product(range(12),repeat=2):
                if x in neg and y in pos and y not in ts:continue
                if x!=y and rng.random()<.07:f.add_edge(x,y)
            gain,_=maximum_ideal(f,w);assert gain==0;stats['augmentation_checks']+=1
        rec=dict(group=row['group'],spec=s,entries=ts,mandatory_edges=sorted(g.edges),coverage=[sorted(a),sorted(b)],exclusive_overlap=shape,disjoint_allocations=count,example_ancestors=[sorted(K),sorted(L)]);rows.append(rec);examples.setdefault(str(shape),rec)
    native=[]
    for r in c['pinned']:
        w=r['witness'];g,ts,B=mandatory(w['spec']);t=fixed_transducer(clone(w['initial']),w['trace'],{int(a):b for a,b in w['mapping'].items()});actual=phase_graph(t);pos=set(g);assert set(g.edges)<=set(actual.edges);assert all(B[x]<=nx.descendants(actual.subgraph(pos),x)|{x} for x in ts);z=certify(w,32);native.append(dict(witness=w,certificate=z));stats['native_controls']+=1;stats['native_replay_periods']+=z['replay']['periods'];stats['native_pump_rewrites']+=z['pump']['rewrites']
    return dict(stats=dict(stats),hist=[[*k[0],k[1],v] for k,v in sorted(hist.items())],rows=rows,examples=examples,native=native)
if __name__=='__main__':
    r=experiment();write('g128_balance.json',r);print(r['stats'],r['hist'],flush=True)
