"""Minimal forbidden families and bounded cooperative closure."""
from g113_algebra import *
from g112_macro import free,admissible

def trap(k,hybrid=False):
    assert k>=1
    u=Universe(capacity=8192,fuel=1000000);ps=[]
    if hybrid:
        a=u.new_agent('gamma');b=u.new_agent('delta');u.connect((a,0),(b,0));ps.append((a,b));u.connect((a,2),(b,1));x=u.new_agent('gamma');u.connect((x,0),(b,2));left=(a,1);right=None
    else:
        x=u.new_agent('gamma');left=(x,0);right=(x,1)
    for _ in range(k):
        a=u.new_agent('delta');b=u.new_agent('delta');u.connect((a,0),(b,0));u.connect(left,(a,1));left=(b,1);ps.append((a,b))
    if right is not None:u.connect(left,right)
    assert not passive(u)[0];return u,tuple(ps)

def families():
    rows=[];c=Counter()
    for hybrid in (False,True):
        for k in range(1,9):
            u,ps=trap(k,hybrid);v,b=predict(u,ps);f=obstruction(v);assert len(f)==1 and len(f[0]['basin'])==1
            assert f[0]['kind']==('free' if hybrid else 'cycle')
            # All maximal proper subsets are safe, sufficient by heredity.
            for p in ps:
                sub=tuple(q for q in ps if q!=p);z,g=predict(u,sub);assert not obstruction(z);native(u,sub,z,g);c['proper_checks']+=1
            for order in (ps,ps[::-1]):native(u,order,v,b);c['full_orders']+=1
            if len(ps)<=5:
                for order in permutations(ps):native(u,order,v,b);c['permutation_checks']+=1
            rows.append(dict(hybrid=hybrid,k=k,initial=u.state(),batch=ps,terminal=v.state(),obstructions=f))
    return dict(stats=dict(c),rows=rows)

def options(u,cap=24):
    ps=u.active_pairs()
    for k in range(2,min(3,len(ps))+1):
        for batch in combinations(ps,k):
            v,b=predict(u,batch)
            if obstruction(v):yield batch,None,'shed';continue
            if free(v)!=free(u):yield batch,None,'free_loss';continue
            if not admissible(v):yield batch,None,'flow_or_one_sided';continue
            if len(v.agents)>cap:yield batch,None,'population_budget';continue
            native(u,batch,v,b);yield batch,v,'ok'

def closure(u,cap=24,limit=48):
    nodes=[u.state()];keys={canon(u):0};arcs=[];c=Counter();i=0
    while i<len(nodes) and i<limit:
        v=clone(nodes[i]);c['expanded']+=1
        for batch,z,status in options(v,cap):
            c['options']+=1;c[status]+=1
            if z is None:continue
            k=canon(z);c['native_steps']+=len(batch)
            if k not in keys:keys[k]=len(nodes);nodes.append(z.state())
            arcs.append([i,keys[k],batch]);
        i+=1
    g=nx.DiGraph();g.add_nodes_from(range(len(nodes)));g.add_edges_from((a,b) for a,b,_ in arcs)
    if not nx.is_directed_acyclic_graph(g):return dict(status='cycle',stats=dict(c),nodes=nodes,arcs=arcs,cycle=nx.find_cycle(g))
    longest=nx.dag_longest_path_length(g);status='node_budget' if i<len(nodes) else 'population_budget' if c['population_budget'] else 'acyclic'
    return dict(status=status,stats=dict(c),nodes=len(nodes),longest=longest)

def experiment():
    c=Counter();rows=[];examples={}
    for n in (8,12,16):
        selected=0
        for u in forest_sample(n,350,113000+n):
            c['generated']+=1
            if not admissible(u):continue
            c['admissible']+=1
            opts=[(p,z) for p,z,s in options(u) if z is not None and len({u.agents[a]!=u.agents[b] for a,b in p})==2]
            if not opts:continue
            c['hybrid_safe_roots']+=1
            for p,z in opts:
                c['hybrid_options']+=1
                nexts=[(q,w) for q,w,s in options(z) if w is not None]
                if nexts:
                    c['hybrid_with_successor']+=1
                    q,w=nexts[0];examples.setdefault('successive',dict(initial=u.state(),batches=[p,q],intermediate=z.state(),terminal=w.state()))
            if selected>=24:continue
            selected+=1;r=closure(u);c['closures']+=1;c[r['status']]+=1;c['max_length']=max(c['max_length'],r.get('longest',0));c.update({x:r['stats'].get(x,0) for x in ('expanded','options','ok','native_steps')});cl=path(u);c['class_'+cl['status']]+=1
            rows.append(dict(initial=u.state(),closure=r,classification=cl))
    return dict(stats=dict(c),rows=rows,examples=examples)
if __name__=='__main__':
    r=families();write('g113_families.json',r);print('families',r['stats'],flush=True);r=experiment();write('g113_cooperative.json',r);print('closure',r['stats'],flush=True)
