"""Exhaustive initial single-switch catalogue; selected native trajectories only."""
from g135_identity import *

def run():
    s=json.load(open('g134_seed.json'));start=clone(s['witness']['initial']);ref=clone(start);keys={canon(ref)}
    for p in s['witness']['trace']:ref.rewrite(*p);keys.add(canon(ref))
    wires=sorted(edge(a,b) for a,b in start.wires.items() if a<b);rows=[];stats=Counter();rng=random.Random(135003)
    for (a,b),(c,d) in itertools.combinations(wires,2):
        for join in (((a,c),(b,d)),((a,d),(b,c))):
            v=clone(start)
            for x,y in ((a,b),(c,d)):del v.wires[x],v.wires[y]
            for x,y in join:v.connect(x,y)
            v.validate();initial=v.state();results=[]
            for policy in ('creation_first','random'):
                u=clone(v);seen=set();trace=[];peak=len(u.agents)
                for step in range(129):
                    cy=mixed_cycle(u)
                    if cy:
                        status='growth_certificate';old=len(u.agents);pump=[]
                        for _ in range(8):cy,p=cycle_step(u,cy);pump.append(list(p))
                        assert len(u.agents)==old+16;break
                    k=canon(u)
                    if k in keys:status='reference_identity_reached';break
                    if not u.active_pairs():status='terminal';break
                    if k in seen:status='other_selected_return';break
                    if step==128:status='step_budget';break
                    seen.add(k);ps=u.active_pairs();p=rng.choice(ps) if policy=='random' else min(ps,key=lambda p:(u.agents[p[0]]==u.agents[p[1]],p));u.rewrite(*p);trace.append(p);peak=max(peak,len(u.agents))
                z=dict(policy=policy,status=status,steps=len(trace),peak=peak,trace=trace)
                if status=='growth_certificate':z['growth_steps']=pump
                results.append(z);stats[policy+'_'+status]+=1;stats['steps']+=len(trace)
            rows.append(dict(cut=((a,b),(c,d)),join=join,results=results))
    return dict(stats=dict(stats),rows=rows)
if __name__=='__main__':z=run();json.dump(z,open('g135_rewire.json','w'));print(z['stats'],flush=True)
