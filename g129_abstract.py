"""Exact paired-open labelled defect routing enumeration (abstract, not native)."""
from itertools import combinations,permutations,product
from collections import Counter
from functools import lru_cache
from math import factorial
from g129_lineage import read,write
import networkx as nx

@lru_cache(None)
def one_species(B,R,opposite_R):
    # B,R are local splice slots 0..5; owner = slot//2.
    # Sinks 0..2 are same-sign annihilation principals; 3+ are
    # opposite-sign directed-return defect inputs. Each has one birth.
    assert len(B)==3+opposite_R
    total=good=0;first=None;hist=Counter();base=sum(1<<a for a in {r//2 for r in R})
    for perm in permutations(range(len(B))):
        # perm indexed by birth slot, value = sink.
        pred=[0,0,0];mask=base
        for b,j in zip(B,perm):
            if j<3:pred[j]|=1<<(b//2)
            else:mask|=1<<(b//2)
        while True:
            old=mask
            for j in range(3):
                if mask>>j&1:mask|=pred[j]
            if mask==old:break
        hist[mask.bit_count()]+=1;total+=1
        if mask==7:
            good+=1
            if first is None:first=list(perm)
    assert total==factorial(len(B))
    return total,good,first,dict(hist)

def experiment():
    stats=Counter();hist=Counter();examples={};rows=[]
    for q0,q1 in product(range(6),repeat=2):
        slots=[(s,j) for s,q in enumerate((q0,q1)) for j in range(6) if j!=q]
        for rr in combinations(slots,2):
            R=[tuple(j for s,j in rr if s==k) for k in (0,1)];B=[tuple(j for j in range(6) if j!=q and j not in R[s]) for s,q in enumerate((q0,q1))];r0,r1=map(len,R)
            a=one_species(B[0],R[0],r1);b=one_species(B[1],R[1],r0);total=a[0]*b[0];good=a[1]*b[1]
            stats['local_allocations']+=1;stats['routing_pairs']+=total;stats['full_ancestry_pairs']+=good;stats['allocations_with_full_ancestry']+=bool(good)
            for k,v in [('allocations',1),('routes',total),('full',good)]:hist[r0,k]+=v
            # Independent graph verification for one full assignment of each allocation.
            if good:
                g=nx.DiGraph();g.add_nodes_from((s,j) for s in (0,1) for j in range(3));g.add_nodes_from(('entry',k) for k in range(2));retmap={r:k for k,r in enumerate(rr)}
                for (s,j),k in retmap.items():g.add_edge((s,j//2),('entry',k))
                for s,p in enumerate((a[2],b[2])):
                    for j,k in zip(B[s],p):
                        sink=(s,k) if k<3 else ('entry',retmap[1-s,R[1-s][k-3]])
                        g.add_edge((s,j//2),sink)
                assert all(any(nx.has_path(g,(s,j),('entry',k)) for k in range(2)) for s in (0,1) for j in range(3))
                stats['graph_checks']+=1;examples.setdefault(str(r0),dict(Q=[q0,q1],R=R,B=B,permutations=[a[2],b[2]],edges=list(g.edges)))
            rows.append(dict(Q=[q0,q1],R=R,B=B,total=total,full=good,coverage_hist=[a[3],b[3]]))
    return dict(stats=dict(stats),hist=[[r,k,v] for (r,k),v in sorted(hist.items())],examples=examples,rows=rows)
if __name__=='__main__':
    z=experiment();write('g129_abstract.json',z);print(z['stats'],z['hist'],flush=True)
