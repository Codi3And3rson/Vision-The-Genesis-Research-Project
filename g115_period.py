"""Finite native zero-shedding closure with population excursions, and exact period lifting."""
from g114_return import *
from g115_polynomial import Solver

def lift(nodes,edges,cycle,periods=16):
    u=clone(nodes[cycle[0][0]]);start=clone(u);peak=len(u.agents);steps=0
    for _ in range(periods):
        for a,b in cycle:
            rep=clone(nodes[a]);m=correspondence(rep,u);assert m is not None
            p=edges[a,b];u.rewrite(*(m[x] for x in p));steps+=1
            assert not passive(u)[0] and correspondence(u,clone(nodes[b])) is not None
            peak=max(peak,len(u.agents))
        assert correspondence(u,start) is not None
    return dict(periods=periods,steps=steps,peak=peak,terminal=u.state())

def closure(u,excursion=6,limit=128):
    n=len(u.agents);lo=max(0,n-excursion);hi=n+excursion;F=free(u);nodes=[u.state()];keys={canon(u):0};g=nx.DiGraph();g.add_node(0);edges={};depth=[0];parents=[None];c=Counter();example=None;i=0
    while i<len(nodes) and i<limit:
        v=clone(nodes[i]);s=Solver(v);z=s.solve();c['expanded']+=1
        safe=[s.unrank(m,a,k)[0] for m,a in ((1,0),(0,1)) for k in range(z.get((m,a),0))]
        c['options']+=len(v.active_pairs());c['shed_excluded']+=len(v.active_pairs())-len(safe)
        for p in safe:
            w=clone(v);w.rewrite(*p);assert not passive(w)[0]
            if free(w)!=F:c['free_excluded']+=1;continue
            if not lo<=len(w.agents)<=hi:c['population_excluded']+=1;continue
            c['retained']+=1;k=canon(w)
            if k not in keys:
                keys[k]=len(nodes);nodes.append(w.state());depth.append(depth[i]+1);parents.append((i,p))
            j=keys[k];assert correspondence(w,clone(nodes[j])) is not None;c['maps']+=1
            if len(w.agents)==n and depth[i]>=1:
                c['population_return_options']+=1;c['owner_matches']+=signature(w)==signature(u)
            g.add_edge(i,j);edges.setdefault((i,j),p)
            # Store a same-population return path with excursion >=4, when encountered.
            if example is None and len(w.agents)==n and depth[i]>=3:
                chain=[(i,p,w.state())];a=i
                while parents[a] is not None:
                    b,q=parents[a];chain.append((b,q,nodes[a]));a=b
                chain.reverse();pops=[n]+[len(st['agents']) for a,q,st in chain]
                if max(abs(t-n) for t in pops)>=4:
                    example=dict(populations=pops,edges=[dict(initial=nodes[a],pair=q,terminal=st) for a,q,st in chain])
        i+=1
    cy=None
    if not nx.is_directed_acyclic_graph(g):
        cy=nx.find_cycle(g);witness=[dict(initial=nodes[a],pair=edges[a,b],next=nodes[b]) for a,b in cy]
        check=lift(nodes,edges,cy);q=quotient(clone(nodes[cy[0][0]]),limit=512,bound=64)
        return dict(status='cycle',stats=dict(c),nodes=len(nodes),witness=witness,lift=check,unrestricted=q,example=example)
    return dict(status='complete_window' if i==len(nodes) else 'node_budget',stats=dict(c),nodes=len(nodes),longest=nx.dag_longest_path_length(g),population_min=min(len(x['agents']) for x in nodes),population_max=max(len(x['agents']) for x in nodes),example=example)

def experiment():
    c=Counter();rows=[];examples=[]
    for i,r in enumerate(read('g114_return.json')['rows']):
        u=clone(r['initial']);a=closure(u,6,96);c['roots']+=1;c[a['status']]+=1;c.update(a['stats']);c['nodes']+=a['nodes'];c['longest']=max(c['longest'],a.get('longest',0))
        if a.get('example'):
            c['excursion_return_roots']+=1
            if len(examples)<8:examples.append(dict(index=i,**a['example']))
        rows.append(dict(index=i,initial=u.state(),result={k:v for k,v in a.items() if k!='example'}))
    return dict(stats=dict(c),rows=rows,examples=examples)
if __name__=='__main__':
    r=experiment();write('g115_period.json',r);print(r['stats'],flush=True)
