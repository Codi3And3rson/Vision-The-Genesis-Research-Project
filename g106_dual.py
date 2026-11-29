"""Dual-rupture starting grammar: both annihilations initially active.
No initial mixed redex; every further mixed event must be exposed natively.
"""
from g106_macro import *
from g064_recurrence import matchings

def generate_dual(n,attempts=800,seed=106106):
    rng=random.Random(seed);seen=set()
    for i in range(attempts if n>4 else 1):
        kinds=['gamma','gamma','delta','delta']+[rng.choice(('gamma','delta')) for _ in range(n-4)]
        base=Universe(capacity=8192,fuel=1000000)
        for k in kinds:base.new_agent(k)
        base.connect((1,0),(2,0));base.connect((3,0),(4,0));ports=[(a,p) for a in base.agents for p in range(3) if (a,p) not in base.wires]
        if n==4:layouts=matchings(ports,True)
        else:
            rng.shuffle(ports);m=len(ports)//2 if i%2==0 else rng.randrange(len(ports)//2+1);layouts=[list(zip(ports[:2*m:2],ports[1:2*m:2]))]
        for es in layouts:
            u=clone(base)
            for p,q in es:u.connect(p,q)
            if mixed_pairs(u) or len(rooted(u,1)[1])!=n:continue
            key=canon(u)
            if key in seen:continue
            seen.add(key);yield u

def dual_run():
    data={};rows=[];stats=Counter()
    for n in (4,6,8,10,12):
        a=run(generate_dual(n,1800,106106+n),bound=96,limit=800)
        print(n,a['counts'],a['stats'],flush=True);data[n]=a['counts'];stats.update(a['stats']);rows.extend(dict(n=n,**r) for r in a['rows'])
    return dict(counts=data,stats=dict(stats),rows=rows)
if __name__=='__main__':write('g106_dual.json',dual_run())

def verify_dual():
    from g095_cycle_growth import directed_cycle
    from g106_verify import complete
    s=Counter();h=Counter();a=Counter()
    for i,r in enumerate(read('g106_dual.json')['rows']):
        u=clone(r['initial']);assert not mixed_pairs(u);assert {u.agents[p[0]] for p in u.active_pairs()}=={'gamma','delta'};v=clone(u)
        for p in r['prefix']:v.rewrite(*p);s['prefix_rewrites']+=1
        assert v.agents==clone(r['terminal']).agents and v.wires==clone(r['terminal']).wires
        if r['status']=='terminal':assert not v.active_pairs();s['terminal']+=1
        else:
            assert r['status']=='flow_growth';c=r['cycle'];n=len(v.agents);h[len(c)]+=1;s['flow_growth']+=1;s['new_at_witness']+=not bool(directed_cycle(v))
            for _ in range(8):c,_=cycle_step(v,c);s['flow_rewrites']+=1
            assert len(v.agents)==n+16
        s['rows']+=1
        if i%73==0 and r['status']=='terminal':
            x=complete(u);y=complete(u,True);assert x['status']==y['status']=='closed' and x['peak']==y['peak'] and x['normal']==y['normal'];a['graphs']+=1;a['full_states']+=x['states'];a['macro_states']+=y['states'];a['full_edges']+=x.get('edges',0);a['macro_edges']+=y.get('edges',0)
    return dict(stats=dict(s),cycle_lengths=dict(h),closure=dict(a))
