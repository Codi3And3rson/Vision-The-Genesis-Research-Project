"""Follow four unresolved rewired cases under fair epochs; certify if possible."""
import json,random
from g135_identity import clone,canon,mixed_cycle,cycle_step
from g110_passive import passive
from g064_recurrence import rooted,verify_mapping
from g123_routing import fixed_transducer
def correspondence(a,b):
    def components(u):
        unseen=set(u.agents);out=[]
        while unseen:
            _,ids=rooted(u,min(unseen));unseen.difference_update(ids);out.append(min((rooted(u,i) for i in ids),key=lambda x:x[0]))
        return sorted(out,key=lambda x:x[0])
    aa,bb=components(a),components(b);assert [x[0] for x in aa]==[x[0] for x in bb];m={x:y for (_,xs),(_,ys) in zip(aa,bb) for x,y in zip(xs,ys)};assert verify_mapping(a,b,m);return m
from g119_period import phase_graph,maximum_ideal,transducer,instantiate,Run,ready
from g120_compensation import exact
from genesis_kernel import Universe

def run():
    seed=json.load(open('g134_seed.json'));rows=[];rng=random.Random(135005)
    for i,r in enumerate(json.load(open('g135_rewire.json'))['rows']):
        if r['results'][0]['status']!='other_selected_return':continue
        u=clone(seed['witness']['initial'])
        for a,b in r['cut']:del u.wires[tuple(a)],u.wires[tuple(b)]
        for a,b in r['join']:u.connect(tuple(a),tuple(b))
        initial=u.state();seen={};trace=[];peak=len(u.agents);status='budget'
        for epoch in range(512):
            k=canon(u)
            if k in seen:
                st,j=seen[k];v=clone(st);period=trace[j:];m=correspondence(v,u);assert m is not None and set(v.active_pairs())<=set(period);t=fixed_transducer(v,period,m);g=phase_graph(t);w=t['weights'];z=exact(g,w);status='bounded_period' if z['gain']==0 else 'unbounded_period';out=dict(initial=initial,entry=st,prefix=trace[:j],trace=period,mapping=m,phase_edges=[[a,b,d['lag']] for a,b,d in g.edges(data=True)],bound=z,period_population=len(v.agents),passive=sorted(passive(v)[0]));break
            seen[k]=(u.state(),len(trace));ps=u.active_pairs()
            if not ps:status='terminal';break
            rng.shuffle(ps)
            for p in ps:
                assert p in u.active_pairs();u.rewrite(*p);trace.append(p);peak=max(peak,len(u.agents))
            if mixed_cycle(u):status='growth';break
            if len(u.agents)>256:status='population_budget';break
        row=dict(index=i,status=status,steps=len(trace),peak=peak)
        if status.endswith('_period'):row.update(out)
        rows.append(row);print(i,status,len(trace),peak,('period '+str(len(period))+' bound '+str(z)[:100]) if status.endswith('_period') else '',flush=True)
    return rows
if __name__=='__main__':json.dump({'rows':run()},open('g135_mutants.json','w'))
