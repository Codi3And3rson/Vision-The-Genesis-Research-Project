"""Permanent-scaffold removal and independent recurrent extrema for G-135 variants."""
import json,random
import numpy as np
from scipy.optimize import linear_sum_assignment
import networkx as nx
from g122_lineage import strip
from g135_identity import clone,canon
from g135_certify import instantiate
from g134_demo import reference
from g123_routing import fixed_transducer
from g119_period import phase_graph
from g110_passive import passive
from g064_recurrence import rooted
from g107_frozen import project

def extrema(g,w):
    n=len(w);D=np.full((n,n),10**6,dtype=int);np.fill_diagonal(D,0)
    for a,b,d in g.edges(data='lag'):D[a,b]=min(D[a,b],d)
    for k in range(n):D=np.minimum(D,D[:,k,None]+D[None,k,:])
    assert D.max()<10**6
    neg=[i for i,x in enumerate(w) if x<0];pos=[i for i,x in enumerate(w) if x>0]
    a,b=linear_sum_assignment(D[np.ix_(neg,pos)]);pairs=[(neg[i],pos[j]) for i,j in zip(a,b)];cost=2*sum(int(D[i,j]) for i,j in pairs)
    es=[(a,b,d) for a,b,d in g.edges(data='lag')]+[(b,a,-int(D[a,b])) for a,b in pairs];c=[0]*n
    for _ in range(n):
        for a,b,d in es:c[b]=min(c[b],c[a]+d)
    assert all(c[b]<=c[a]+d for a,b,d in es);c=[x-min(c) for x in c];assert sum(x*y for x,y in zip(w,c))==cost
    return dict(extra=cost,counts=c,matching=[[a,b,int(D[a,b])] for a,b in pairs])

def components(u):
    unseen=set(u.agents);out=[]
    while unseen:
        _,xs=rooted(u,min(unseen));unseen.difference_update(xs);out.append(set(xs))
    return out

def run():
    seed=json.load(open('g134_seed.json'));mut=json.load(open('g135_mutants.json'))['rows'];rows=[];rng=random.Random(136001)
    for idx,cert in [('parent',seed['witness'])]+[(str(r['index']),dict(initial=r['entry'],trace=r['trace'],mapping=r['mapping'])) for r in mut]:
        z=strip(cert);u=clone(z['initial']);m={int(a):b for a,b in z['mapping'].items()};tr=z['trace'];t=fixed_transducer(u,tr,m);g=phase_graph(t);w=t['weights'];assert nx.is_strongly_connected(g);assert not passive(u)[0];assert len(components(u))==1
        hi=extrema(g,w);lo=extrema(g,[-x for x in w]);a,sa=instantiate(z,hi['counts']);b,sb=instantiate(z,lo['counts']);N=len(u.agents);assert len(a.agents)==N+hi['extra'] and len(b.agents)==N-lo['extra'];_,peak=reference(dict(witness=z,initial_population=N),64)
        full=clone(cert['initial']);small=clone(z['initial']);p=set(z['removed']);checks=0;component_counts={}
        for _ in range(2048):
            ps=full.active_pairs();assert ps==small.active_pairs() and ps;pair=rng.choice(ps);full.rewrite(*pair);small.rewrite(*pair);v=project(full,p);assert (v.agents,v.wires)==(small.agents,small.wires);assert len(b.agents)<=len(small.agents)<=len(a.agents);checks+=1
            c=components(small);k=sum(bool(set(x)&{i for q in small.active_pairs() for i in q}) for x in c);component_counts[str(k)]=component_counts.get(str(k),0)+1
        rows.append(dict(id=idx,core=z,removed=len(p),initial=N,minimum=len(b.agents),maximum=len(a.agents),period=len(tr),edges=g.number_of_edges(),scc=1,reference_peak=peak,max_cert=hi,min_cert=lo,max_sequence=sa,min_sequence=sb,projection_checks=checks,active_component_counts=component_counts,min_state=b.state()));print(idx,N,len(p),len(b.agents),len(a.agents),component_counts,flush=True)
    return rows
if __name__=='__main__':json.dump({'rows':run()},open('g136_cores.json','w'),indent=2)
