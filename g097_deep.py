"""Longer witnesses: native cleanup preference is a search method, not a law."""
from g097_synthesis import *
from g097_subnets import find_small,certificate

def run(bound=256,steps=1024):
    rows=[];counts=Counter()
    for r in load('g097_subnet_results.json')['rows']:
        if r['status']!='unresolved':continue
        u=Universe.from_state(r['initial']);u.capacity=bound+2;u.fuel=1000000;ps=[];peak=len(u.agents);status='step_bound';w=None
        for i in range(steps+1):
            pairs=u.active_pairs()
            if not pairs:status='quiescent';break
            if len(u.agents)>bound:status='overflow';break
            cy=directed_cycle(u)
            if cy:status='directed_growth';w=dict(cycle=cy);break
            if i%4==0:
                pp=find_pump(u)
                if pp:status='embedded_growth';w=dict(pump_index=pp[0],mapping=pp[1]);break
                if len(u.agents)<=40:
                    h=find_small(u)
                    if h:
                        p,k=h;at=u.state();proof=certificate(u,p,k);status='small_subnet_growth';w=dict(context=at,subnet=p.state(),proof=proof);break
            if i==steps:break
            p=min(pairs,key=lambda p:({u.agents[x] for x in p}=={'gamma','delta'},p));u.rewrite(*p);ps.append(p);peak=max(peak,len(u.agents))
        counts[status]+=1;rows.append(dict(initial=r['initial'],meta=r['meta'],status=status,prefix=ps,peak=peak,terminal=u.state(),**(w or {})))
    return dict(bound=bound,steps=steps,counts=dict(counts),rows=rows)
if __name__=='__main__':save('g097_deep_results.json',run())
