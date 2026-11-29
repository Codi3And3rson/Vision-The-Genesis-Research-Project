"""Restricted zero-loss normal-phase closure, exact topology keys and path ranks."""
from g112_exchange import *
from g109_boundary import boundary_matrix
from g111_validate import records

def free(u):return 3*len(u.agents)-len(u.wires)
def kind(u,p):return u.agents[p[0]]!=u.agents[p[1]]
def admissible(u):return not mixed_cycle(u) and all(defect(u)[0])

def step(u,p,cap):
    v,w,rule=observe(u,p)
    if w:return None,'shed'
    if free(v)!=free(u):return None,'free_loss'
    if not admissible(v):return None,'flow_or_one_sided'
    if len(v.agents)>cap:return None,'population_budget'
    return v,'ok'

def saturate(u,mixed,cap,steps=64):
    v=clone(u);trace=[]
    while True:
        ps=[p for p in v.active_pairs() if kind(v,p)==mixed]
        if not ps:return v,trace,'ok'
        if len(trace)>=steps:return None,trace,'step_budget'
        w,status=step(v,ps[0],cap)
        if w is None:return None,trace,status
        trace.append(list(ps[0]));v=w

def closure(initial,mixed,cap=24,limit=96):
    c=Counter();v,prefix,s=saturate(initial,mixed,cap)
    if v is None:return dict(status='prefix_'+s,stats=dict(c),prefix=prefix)
    nodes=[v.state()];keys={canon(v):0};arcs=[];i=0
    while i<len(nodes):
        if i>=limit:return dict(status='node_budget',stats=dict(c),nodes=len(nodes),prefix=prefix)
        u=clone(nodes[i]);assert not any(kind(u,p)==mixed for p in u.active_pairs());c['expanded']+=1
        for p in u.active_pairs():
            c['options']+=1;w,s=step(u,p,cap)
            if w is None:c[s]+=1;continue
            z,trace,s=saturate(w,mixed,cap)
            if z is None:c[s]+=1;continue
            k=canon(z);c['retained']+=1;c['native_steps']+=1+len(trace)
            if k not in keys:keys[k]=len(nodes);nodes.append(z.state())
            arcs.append([i,keys[k],[list(p)]+trace]);
        i+=1
    g=nx.DiGraph();g.add_nodes_from(range(len(nodes)));g.add_edges_from((a,b) for a,b,t in arcs)
    if not nx.is_directed_acyclic_graph(g):return dict(status='cycle',stats=dict(c),nodes=nodes,arcs=arcs,prefix=prefix,cycle=nx.find_cycle(g))
    # Exact nonlinear/topological finite-closure ranking: distance to restricted sink.
    rank={}
    for a in reversed(list(nx.topological_sort(g))):rank[a]=max((rank[b]+1 for b in g.successors(a)),default=0)
    assert all(rank[a]>rank[b] for a,b,t in arcs)
    status='acyclic_budget_edges' if c['population_budget'] or c['step_budget'] else 'acyclic'
    return dict(status=status,stats=dict(c),nodes=len(nodes),longest=rank[0],prefix=prefix)

def search():
    c=Counter();rows=[]
    sources=[('target',i,r) for i,r in enumerate(read('g112_target.json')['rows']) if i%13==0]
    sources += [(name,i,r) for name,i,r in records() if len(r['initial']['agents'])>=6 and i%29==0]
    for name,i,r in sources:
        u=clone(r['initial'])
        if not admissible(u):continue
        for m in (True,False):
            z=closure(u,m);c['roots']+=1;c[('mixed_' if m else 'ann_')+z['status']]+=1
            c['options']+=z['stats'].get('options',0);c['retained']+=z['stats'].get('retained',0)
            c['expanded']+=z['stats'].get('expanded',0);c['native_steps']+=z['stats'].get('native_steps',0)
            c['max_length']=max(c['max_length'],z.get('longest',0));rows.append(dict(source=name,index=i,mixed=m,initial=u.state(),result=z))
    return dict(stats=dict(c),rows=rows)

def nonlinear():
    # Test the inherited exact dependence against genuinely topology-sensitive quantities.
    def vec(u):
        r=owners(u);sizes=Counter(r.values());n=len(u.agents);out=Counter()
        out['owner_pair_sq']=sum(x*x for x in sizes.values())
        out['owner_pair_cube']=sum(x**3 for x in sizes.values())
        for a,b in u.wires.items():
            if a<b and r[a[0]]!=r[b[0]]:out['cross_owner_wires']+=1
        for a,b in u.active_pairs():
            sizes2=core_forest(u)[2];out['partner_size_product']+=sizes2[a]*sizes2[b]
        B=boundary_matrix(u)
        if B is not None:
            M,S,T=B;out['path_square']=sum(x*x for x in M.values());out['path_support']=sum(x>0 for x in M.values());out['path_row_sq']=sum(sum(M[s,t] for t in T)**2 for s in S);out['path_col_sq']=sum(sum(M[s,t] for s in S)**2 for t in T)
        return out,B is not None
    from fractions import Fraction
    rr=read('g111_ranking.json')['witnesses'];sums=Counter();rows=[];all_dag=True
    for r in rr:
        u=clone(r['initial']);v=clone(u);v.rewrite(*r['pair']);a,da=vec(u);b,db=vec(v);all_dag &= da and db
        z={k:b[k]-a[k] for k in a.keys()|b.keys()};w=Fraction(r['weight']);sums.update({k:w*x for k,x in z.items()});rows.append(dict(weight=str(w),changes=z,dag=da and db))
    return dict(all_dag=all_dag,weighted_changes={k:str(v) for k,v in sorted(sums.items())},rows=rows)

if __name__=='__main__':
    r=search();write('g112_macros.json',r);print(r['stats'],flush=True);r=nonlinear();write('g112_nonlinear.json',r);print(r['all_dag'],r['weighted_changes'],flush=True)
