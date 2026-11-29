"""Untrained annihilation-first policy: exhaust all ties, no fitted labels."""
from g116_policy import *

def explore(u,cap=64,limit=1000):
    nodes=[clone(u)];seen={canon(u):0};g=nx.DiGraph();g.add_node(0);arcs=[];parents=[None];c=Counter()
    for i,v in enumerate(nodes):
        if i>=limit:return dict(status='node_budget',nodes=len(nodes),stats=dict(c))
        ps=v.active_pairs();ann=[p for p in ps if v.agents[p[0]]==v.agents[p[1]]];c['expanded']+=1
        if not ps:return dict(status='terminal',nodes=len(nodes),stats=dict(c))
        for p in ann or ps:
            w=clone(v);w.rewrite(*p);c['options']+=1
            if len(w.agents)>cap or passive(w)[0]:
                trace=[list(p)];j=i
                while parents[j] is not None:j,p=parents[j];trace.append(p)
                trace.reverse();z=clone(u)
                for p in trace:z.rewrite(*p)
                assert z.agents==w.agents and z.wires==w.wires and z.tick==w.tick and z.next_id==w.next_id
                return dict(status='population_exit' if len(w.agents)>cap else 'shed_exit',nodes=len(nodes),stats=dict(c),trace=trace,terminal=z.state())
            k=canon(w)
            if k not in seen:seen[k]=len(nodes);nodes.append(w);parents.append((i,list(p)))
            j=seen[k];g.add_edge(i,j);arcs.append([i,j,list(p)])
    scc=list(nx.strongly_connected_components(g));c['scc']=len(scc);c['cyclic_scc']=sum(len(s)>1 or any(g.has_edge(x,x) for x in s) for s in scc);c['peak']=max(len(x.agents) for x in nodes)
    return dict(status='closed_active',nodes=len(nodes),stats=dict(c),states=[v.state() for v in nodes],arcs=arcs)

def fairness():
    rows=dataset();a=read('g116_policy.json');r=a['radius'];allow={k for k,v in fit(rows,r).items() if v=={True}};c=Counter()
    for row in read('g115_certificates.json')['rows']:
        for e in row['period']:
            u=clone(e['initial']);before=set(u.active_pairs())
            def visit(v,d,used):
                if d==4:
                    assert before<=used and correspondence(v,u) is not None;c['paths']+=1;return
                ps=[p for p in v.active_pairs() if view(v,p,r) in allow];assert ps
                for p in ps:
                    w=clone(v);w.rewrite(*p);c['edges']+=1;visit(w,d+1,used|{p})
            visit(u,0,set())
    return dict(c)

def experiment():
    out=[]
    for i,r in enumerate(read('g115_certificates.json')['rows']):
        a=explore(clone(r['initial']));out.append(dict(family=i,result=a));print(i,a['status'],a['nodes'],a['stats'],flush=True)
    return dict(rows=out,fairness=fairness())
if __name__=='__main__':write('g116_priority.json',experiment())
