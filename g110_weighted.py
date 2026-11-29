"""Exact weighted active-core quotient. A finite quotient can certify both
unbounded accumulation of passive material and universal boundedness."""
from g110_passive import *
import networkx as nx

def quotient(initial,limit=2000,bound=128):
    u,f,_=core_forest(initial);nodes=[u.state()];keys={canon(u):0};arcs=[];i=0;stats=Counter();p0=len(f)
    while i<len(nodes):
        if i>=limit:return dict(status='node_budget',stats=dict(stats),nodes=len(nodes))
        v=clone(nodes[i]);stats['expanded']+=1
        for p in v.active_pairs():
            w=clone(v);w.rewrite(*p);z,g,_=core_forest(w);wt=len(g);k=canon(z);stats['edges']+=1
            if len(z.agents)>bound:return dict(status='core_budget',stats=dict(stats),nodes=len(nodes))
            if k not in keys:keys[k]=len(nodes);nodes.append(z.state())
            arcs.append([i,keys[k],wt,p]);stats['shed']+=wt
        i+=1
    graph=nx.DiGraph();graph.add_nodes_from(range(len(nodes)));graph.add_edges_from((i,j) for i,j,w,p in arcs)
    scc=list(nx.strongly_connected_components(graph));ids={v:i for i,c in enumerate(scc) for v in c};positive=[a for a in arcs if a[2]>0 and ids[a[0]]==ids[a[1]]];end=[i for i in graph if graph.out_degree(i)==0];stats['components']=len(scc);stats['positive_cycle_edges']=len(positive);stats['quiescent']=len(end)
    if positive:
        a,b,w,p=positive[0];cycle=[positive[0]]
        path=nx.shortest_path(graph,b,a)
        for x,y in zip(path,path[1:]):cycle.append(next(e for e in arcs if e[:2]==[x,y]))
        status='passive_growth';peak=None
    else:
        dag=nx.DiGraph();dag.add_nodes_from(range(len(scc)))
        for i,j,w,p in arcs:
            a,b=ids[i],ids[j]
            if a==b:assert w==0;continue
            dag.add_edge(a,b,w=max(w,dag.get_edge_data(a,b,{}).get('w',0)))
        dist={ids[0]:p0}
        for a in nx.topological_sort(dag):
            assert a in dist
            for b in dag.successors(a):dist[b]=max(dist.get(b,-1),dist[a]+dag[a][b]['w'])
        peak=max(dist[ids[i]]+len(clone(s).agents) for i,s in enumerate(nodes));status='bounded_terminal' if end else 'bounded_active';cycle=None
    return dict(status=status,stats=dict(stats),nodes=len(nodes),peak=peak,initial_passive=p0,quotient=nodes,arcs=arcs,cycle=cycle)

def full(initial,limit=10000,bound=128):
    ns=[clone(initial)];seen={canon(ns[0])};peak=len(ns[0].agents);c=Counter()
    for u in ns:
        if len(ns)>limit:return None
        c['states']+=1
        for p in u.active_pairs():
            v=clone(u);v.rewrite(*p);peak=max(peak,len(v.agents));c['edges']+=1
            if peak>bound:return None
            k=canon(v)
            if k not in seen:seen.add(k);ns.append(v)
    return dict(peak=peak,stats=dict(c))

def simple_growth():
    u=Universe(capacity=8192,fuel=1000000);g=u.new_agent('gamma');d=u.new_agent('delta');u.connect((g,0),(d,0));u.connect((g,1),(d,1));r=quotient(u);assert r['status']=='passive_growth' and r['nodes']==1 and r['cycle'][0][2]==2
    v=clone(u);pop=[];pairs=[]
    for i in range(128):
        w,f,_=core_forest(v);assert canon(w)==canon(u) and len(f)==2*i;pop.append(len(v.agents));p=v.active_pairs()[0];v.rewrite(*p);pairs.append(p)
    pop.append(len(v.agents));assert pop[-1]==258
    return dict(initial=u.state(),result=r,population=pop,pairs=pairs,terminal=v.state())

def experiment():
    c=Counter();records=[];rs=read('g110_classify.json')['rows'];
    for i,r in enumerate(rs):
        if r['status']!='terminal' or (len(clone(r['initial']).agents)>6 and i%12):continue
        u=clone(r['initial']);a=quotient(u,limit=1000,bound=128);b=full(u,limit=2000,bound=128);c['roots']+=1;c[a['status']]+=1
        if b is not None:
            assert a['status']=='bounded_terminal' and a['peak']==b['peak'];c['comparisons']+=1;c['full_states']+=b['stats']['states'];c['full_edges']+=b['stats']['edges'];c['core_states']+=a['nodes'];c['core_edges']+=a['stats']['edges']
        else:c['full_budget']+=1
        records.append(dict(index=i,initial=u.state(),weighted={k:v for k,v in a.items() if k not in ('quotient','arcs')},full=b))
    return dict(stats=dict(c),rows=records,growth=simple_growth())
if __name__=='__main__':
    r=experiment();write('g110_weighted.json',r);print(r['stats'],r['growth']['result']['status'],flush=True)
