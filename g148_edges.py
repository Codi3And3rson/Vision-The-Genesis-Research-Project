"""Independently verify each base causal edge lifts to a perfect matching of event copies."""
import json,itertools
from g148_cover import setup,clone
from g123_routing import fixed_transducer
from g119_period import phase_graph
import networkx as nx

def check(r,c):
    b,tr,m=setup(c['core']);g=phase_graph(fixed_transducer(b,tr,m));d,K=r['degree'],r['period'];T=len(tr);w=r['witness'];u=clone(w['initial']);h=phase_graph(fixed_transducer(u,w['trace'],{int(a):z for a,z in w['mapping'].items()}));assert len(h)==d*K*T
    n=0
    for a,b,lag in g.edges(data='lag'):
        for k in range(K):
            v=(k*T+b)*d;s=(((k-lag)%K)*T+a)*d
            # Source superperiod is floor((k-lag)/K), target superperiod zero.
            dl=-((k-lag)//K)
            assert any(all(h.has_edge(s+i,v+j) and h[s+i][v+j]['lag']==dl for i,j in enumerate(p)) for p in itertools.permutations(range(d))),(r['id'],d,K,a,b,lag,k)
            n+=1
    return dict(id=r['id'],degree=d,mode=r['mode'],matching_checks=n,matched_copy_dependencies=n*d,lifted_edges=h.number_of_edges(),scc=nx.number_strongly_connected_components(h))

def main():
    cores={c['id']:c for c in json.load(open('g136_cores.json'))['rows']};out=[]
    for r in json.load(open('g148_cover.json'))['representatives']:
        z=check(r,cores[r['id']]);out.append(z);print(z,flush=True)
    json.dump(dict(rows=out),open('g148_edges.json','w'),indent=2)
if __name__=='__main__':main()
