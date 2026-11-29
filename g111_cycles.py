"""Lift finite positive cycles from canonical quotient to full native states."""
from g111_forest import *
from g064_recurrence import verify_mapping

def components(u):
    unseen=set(u.agents);out=[]
    while unseen:
        _,ids=rooted(u,min(unseen));unseen.difference_update(ids)
        out.append(min(rooted(u,x) for x in ids))
    return sorted(out)

def mapping(a,b):
    aa,bb=components(a),components(b);assert len(aa)==len(bb)
    m={}
    for (ka,xa),(kb,xb) in zip(aa,bb):assert ka==kb;m.update(zip(xa,xb))
    assert verify_mapping(a,b,m);return m

def lift(initial,repeat=16):
    r=quotient(clone(initial),64,16);assert r['status']=='passive_growth';states=r['quotient'];arcs=r['arcs'];cy=r['cycle'];start=cy[0][0]
    g=nx.DiGraph();g.add_nodes_from(range(len(states)));g.add_edges_from((a,b) for a,b,w,p in arcs)
    route=nx.shortest_path(g,0,start);prefix=[next(e for e in arcs if e[:2]==[x,y]) for x,y in zip(route,route[1:])]
    v=clone(initial);trace=[];pops=[]
    def step(e):
        a,b,w,p=e;core,f,_=core_forest(v);m=mapping(clone(states[a]),core);pair=sorted(m[x] for x in p);rule=v.rewrite(*pair);z,h,_=core_forest(v);assert canon(z)==canon(clone(states[b])) and len(h)-len(f)==w
        trace.append(dict(pair=pair,rule=rule,shed=w,pop=len(v.agents)))
    for e in prefix:step(e)
    pops.append(len(v.agents));weight=sum(e[2] for e in cy);assert weight>0
    for i in range(repeat):
        for e in cy:step(e)
        pops.append(len(v.agents));assert pops[-1]==pops[0]+(i+1)*weight
    return dict(initial=initial,prefix=prefix,cycle=cy,cycle_weight=weight,repeat=repeat,populations=pops,trace=trace,terminal=v.state())

def run():
    rows=[lift(r['initial']) for r in read('g111_closures.json')['rows'] if r['weighted']['status']=='passive_growth'];return dict(stats=dict(roots=len(rows),native_steps=sum(len(r['trace']) for r in rows),periods=sum(r['repeat'] for r in rows)),rows=rows)
if __name__=='__main__':
    r=run();write('g111_cycles.json',r);print(r['stats'])
