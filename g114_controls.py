"""Native classification replay and unrestricted controls for selected roots."""
from g114_return import *

def experiment():
    c=Counter();rows=[]
    for i,r in enumerate(read('g114_return.json')['rows']):
        u=clone(r['initial']);p=path(u,steps=128,bound=128);v=clone(u);total=0
        for pair,w,rule in p['trace']:
            assert v.rewrite(*pair)==rule;total+=w;z,f,_=core_forest(v);assert len(f)==total;c['native_replay']+=1
        z,f,_=core_forest(v);assert canon(z)==canon(clone(p['terminal']))
        s=p['status'];c[s]+=1
        if s=='terminal':assert not v.active_pairs()
        if s=='flow_growth':
            cy=mixed_cycle(v);assert cy;n=len(v.agents)
            for _ in range(8):cy,pair=cycle_step(v,cy);c['growth_steps']+=1
            assert len(v.agents)==n+16
        q=None
        if i%8==0 or r['result']['status']!='complete_acyclic':
            q=quotient(u,limit=64,bound=32);c['unrestricted_'+q['status']]+=1
            if q['status']=='bounded_terminal':assert s=='terminal'
            if q['status']=='passive_growth':assert s!='terminal'
            if q['status']=='bounded_active':raise AssertionError('candidate')
        rows.append(dict(index=i,classification=p,unrestricted=q))
    return dict(stats=dict(c),rows=rows)
if __name__=='__main__':
    r=experiment();write('g114_controls.json',r);print(r['stats'],flush=True)
