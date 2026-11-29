"""Independent native stress of the non-passive but never-consumed scaffolds."""
from g122_scaffold import *
from g118_cycle import cycle_step

def experiment():
    rows=[];stats=Counter()
    for i,r in enumerate(read('g122_scaffold.json')['rows']):
        c=r['certificate'];u=clone(c['initial']);p=set(r['reduced']['removed'])
        if p&passive(u)[0]:continue
        assert len(p)==1
        full=repeat_cert(c,128);a=clone(u);b=project(u,p)
        for q in full['trace']:
            assert a.active_pairs()==b.active_pairs() and not set(q)&p;a.rewrite(*q);b.rewrite(*q);z=project(a,p);assert z.agents==b.agents and z.wires==b.wires;assert not p&passive(a)[0]
        assert verify_mapping(u,a,full['mapping']) and all(full['mapping'][x]==x for x in p)
        stats['periods']+=128;stats['period_rewrites']+=len(full['trace'])
        a=clone(u);b=project(u,p);cy=mixed_cycle(b);assert cy;steps=[]
        for _ in range(64):
            cy,q=cycle_step(b,cy);assert not set(q)&p;a.rewrite(*q);z=project(a,p);assert z.agents==b.agents and z.wires==b.wires;assert a.active_pairs()==b.active_pairs() and not p&passive(a)[0];steps.append(list(q))
        assert len(a.agents)==len(u.agents)+128;stats['growth_rewrites']+=len(steps);stats['controls']+=1
        rows.append(dict(index=i,periods=128,period_rewrites=len(full['trace']),growth_trace=steps,growth_population=len(a.agents),permanent=sorted(p)))
    return dict(stats=dict(stats),rows=rows)
if __name__=='__main__':
    z=experiment();write('g122_scaffold_stress.json',z);print(z['stats'],flush=True)
