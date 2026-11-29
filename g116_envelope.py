"""Exact finite population-window observer, and bounded adversarial perturbations."""
from g116_policy import *

def envelope(initial,cap=16,limit=3000):
    u=clone(initial);nodes=[u];keys={canon(u):0};g=nx.DiGraph();g.add_node(0);arcs=[];c=Counter();exits=[]
    for i,v in enumerate(nodes):
        if i>=limit:return dict(status='node_budget',nodes=len(nodes),stats=dict(c))
        c['expanded']+=1
        for p in v.active_pairs():
            w=clone(v);w.rewrite(*p);c['options']+=1
            if passive(w)[0] or free(w)!=free(u) or len(w.agents)>cap:
                reason='shed' if passive(w)[0] else 'free_loss' if free(w)!=free(u) else 'population';c['exit_'+reason]+=1;exits.append([i,list(p),reason]);continue
            k=canon(w)
            if k not in keys:keys[k]=len(nodes);nodes.append(w);g.add_node(keys[k])
            j=keys[k];g.add_edge(i,j);arcs.append([i,j,list(p)]);c['retained']+=1
    s=nx.node_connected_component(g.to_undirected(),0) # all nodes reachable from initial by construction
    assert len(s)==len(nodes)
    core=next(q for q in nx.strongly_connected_components(g) if 0 in q)
    dist=nx.single_source_shortest_path_length(g.reverse(copy=False),0);c['returnable']=len(core);c['outside']=len(nodes)-len(core);c['max_return_distance']=max(dist.values());c['returnable_edges']=sum(i in core and j in core for i,j,p in arcs);c['core_exit']=sum(i in core and j not in core for i,j,p in arcs)+sum(i in core for i,p,r in exits)
    # Any sequence retained inside SCC can reach the original, but no assertion of fairness or mandatory return.
    assert set(dist)==core
    return dict(status='complete_window',nodes=len(nodes),stats=dict(c),states=[v.state() for v in nodes],arcs=arcs,exits=exits,core=sorted(core),dist=dist)

def experiment():
    rr=read('g115_certificates.json')['rows'];out=[]
    for i,r in enumerate(rr):
        u=clone(r['initial']);q=envelope(u);print(i,q['status'],q['stats'],flush=True);out.append(dict(family=i,initial=u.state(),result=q))
    return dict(rows=out)
if __name__=='__main__':write('g116_envelope.json',experiment())
