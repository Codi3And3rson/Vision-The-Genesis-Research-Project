"""Fair growth epochs and unrestricted terminal controls."""
from g117_gates import *
from g106_flow import cycle_check

def transport(u,c,p):
    # G-107 absorbing-cycle lemma, implemented by explicit witness transport.
    cycle_check(u,c);members={x[0] for x,y in c};touch=members.intersection(p)
    if touch:
        assert len(touch)==2 and u.agents[p[0]]!=u.agents[p[1]]
        i=next(i for i,(x,y) in enumerate(c) if {x[0],y[0]}==set(p) and x[1]==y[1]==0)
        c=c[i:]+c[:i];c,q=cycle_step(u,c);assert tuple(p)==q
    else:
        u.rewrite(*p);cycle_check(u,c)
    return c

def fair_epochs(u,epochs=24):
    v=clone(u);c=mixed_cycle(v);assert c;rows=[];stats=Counter();peak=len(v.agents);initial=peak
    for i in range(1,epochs+1):
        start=v.state();batch=v.active_pairs();trace=[];growth=[]
        # Service every pair present at the epoch boundary, then grow.
        for p in batch:
            assert p in v.active_pairs();c=transport(v,c,p);trace.append(p);stats['service_steps']+=1;peak=max(peak,len(v.agents))
        assert not any(set(p)<=set(v.agents) for p in batch)
        # At least one growth step, and attain a strictly increasing target.
        target=initial+4*i
        while len(v.agents)<target or not growth:
            c,p=cycle_step(v,c);growth.append(p);stats['growth_steps']+=1;peak=max(peak,len(v.agents))
        assert len(v.agents)>=target;stats['epochs']+=1;stats['serviced_pairs']+=len(batch)
        rows.append(dict(index=i,start_population=len(start['agents']),service=trace,growth=growth,target=target,end_population=len(v.agents),cycle=c))
    return dict(initial=u.state(),stats=dict(stats),peak=peak,terminal=v.state(),epochs=rows)

def experiment():
    rows=[];c=Counter();starts=[clone(r['initial']) for r in read('g115_certificates.json')['rows']]
    for i,u in enumerate(starts):
        r=fair_epochs(u);c.update(r['stats']);rows.append(dict(family=i,**r));print(i,r['stats'],r['peak'],flush=True)
    return dict(stats=dict(c),rows=rows)

def controls():
    c=Counter();rows=[]
    for i,r in enumerate(read('g117_screen.json')['rows']):
        if r['classification']['status']!='terminal':continue
        u=clone(r['initial']);q=quotient(u,limit=512,bound=64);c[q['status']]+=1;c['roots']+=1
        if q['status']=='bounded_terminal':
            f=full(u,limit=2000,bound=128);c['complete']+=1;c['quotient_states']+=q['nodes'];c['quotient_arcs']+=len(q['arcs'])
            if f is not None:assert f['peak']==q['peak'];c['full_comparisons']+=1;c['full_states']+=f['stats']['states']
        else:f=None
        rows.append(dict(index=i,initial=u.state(),result=q,full=f))
    return dict(stats=dict(c),rows=rows)
if __name__=='__main__':
    import sys
    name=sys.argv[1];r=globals()[name]();write('g117_'+name+'.json',r);print(r['stats'],flush=True)
