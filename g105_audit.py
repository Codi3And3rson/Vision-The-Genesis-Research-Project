"""Independent finite audits for G105: projection commutation, erasure deferral,
polarized sources, and native finite closure. Search limits are not proofs."""
from g105_erasure import *
from g095_cycle_growth import directed_cycle, round_step
from g102_screen import screen,replay_cert
from collections import deque

def make(kinds,es):
    u=Universe(capacity=8192,fuel=1000000)
    for k in kinds:u.new_agent(k)
    for p,q in es:u.connect(p,q)
    return u

def local_audit():
    c=Counter()
    # Complete labelled epsilon-active pair with <=2 context agents, all partial matchings.
    for k in ('gamma','delta','epsilon'):
        for n in range(3):
            for tail in product(('gamma','delta','epsilon'),repeat=n):
                kinds=(k,'epsilon')+tail;ps=[(a,p) for a,t in enumerate(kinds,1) for p in range(ARITY[t]+1) if (a,p) not in ((1,0),(2,0))]
                for es in matchings(ps,True):
                    u=make(kinds,(((1,0),(2,0)),)+es);old=set(binary_pairs(u));v=clone(u);r=v.rewrite(1,2);new=set(binary_pairs(v));assert new==old
                    a=project(u);b=project(v);assert set(b.agents)<=set(a.agents);assert b.wires=={p:q for p,q in a.wires.items() if p[0] in b.agents and q[0] in b.agents}
                    c['erasure_'+r]+=1
                    if bipolar(u):assert bipolar(v);c['bipolar_erasure']+=1
                    for p in old:
                        w=clone(v);w.rewrite(*p);x=clone(u);x.rewrite(*p);x.rewrite(1,2);assert canon(x)==canon(w);c['swap_diamond']+=1
    # Complete labelled binary-active pair with <=2 context agents, at least one epsilon.
    for pair in (('gamma','gamma'),('delta','delta'),('gamma','delta')):
        for n in (1,2):
            for tail in product(('gamma','delta','epsilon'),repeat=n):
                if 'epsilon' not in tail:continue
                kinds=pair+tail;ps=[(a,p) for a,t in enumerate(kinds,1) for p in range(ARITY[t]+1) if (a,p) not in ((1,0),(2,0))]
                for es in matchings(ps,True):
                    u=make(kinds,(((1,0),(2,0)),)+es);v=project(u);r=u.rewrite(1,2);assert v.rewrite(1,2)==r
                    w=project(u);assert w.agents==v.agents and w.wires==v.wires;assert w.active_pairs()==binary_pairs(u);c['projection_'+r]+=1
    return dict(c)

def allowed_matchings(ports,kinds):
    if not ports:yield ();return
    a,*rest=ports
    yield from allowed_matchings(rest,kinds)
    for i,b in enumerate(rest):
        x,y=kinds[a[0]-1],kinds[b[0]-1]
        if x in BINARY and y in BINARY and sign(x,a[1])==sign(y,b[1]):continue
        for t in allowed_matchings(rest[:i]+rest[i+1:],kinds):yield ((a,b),)+t

def bipolar_small(n):
    seen=set()
    for tail in product(('gamma','delta','epsilon'),repeat=n-2):
        kinds=('gamma','delta')+tail;ps=[(a,p) for a,t in enumerate(kinds,1) for p in range(ARITY[t]+1) if (a,p) not in ((1,0),(2,0))]
        for es in allowed_matchings(ps,kinds):
            u=make(kinds,(((1,0),(2,0)),)+es)
            if len(rooted(u,1)[1])!=n:continue
            k=canon(u)
            if k in seen:continue
            seen.add(k);yield u

def normalize(u,maxsteps=48,maxpop=64):
    v=clone(u);p=[]
    for _ in range(maxsteps+1):
        assert bipolar(v);assert binary_pairs(v)==mixed_pairs(v)
        if not mixed_pairs(v):
            boundary=v.state();tail=[]
            while v.active_pairs():
                q=v.active_pairs()[0];assert not binary_pairs(v);v.rewrite(*q);tail.append(q)
            return dict(status='terminal',pairs=p,tail=tail,boundary=boundary,terminal=v.state())
        c=directed_cycle(v)
        if c:return dict(status='cycle',pairs=p,cycle=c,boundary=v.state())
        if len(p)==maxsteps or len(v.agents)+2>maxpop:break
        q=mixed_pairs(v)[0];v.rewrite(*q);p.append(q)
    return dict(status='bounded_search_inconclusive',pairs=p,boundary=v.state())

def small_run():
    rows=[];stats=Counter()
    for n in (2,3,4):
        for u in bipolar_small(n):
            a=normalize(u);stats[(n,a['status'])]+=1;rows.append(dict(n=n,initial=u.state(),**a))
    return dict(stats={str(k):v for k,v in sorted(stats.items())},rows=rows)

def random_run(seed=10501):
    rng=random.Random(seed);rows=[];seen=set();stats=Counter()
    # arbitrary initial binary/epsilon nets, partial matchings, random full-native schedules.
    # use bounded prefixes, not classification. Include all six rules and both polarities.
    for n in (4,6,8,10,12,16):
        for _ in range(100):
            kinds=[rng.choice(('gamma','delta','epsilon')) for _ in range(n)]
            ps=[(a,p) for a,t in enumerate(kinds,1) for p in range(ARITY[t]+1)];rng.shuffle(ps);es=[(ps[i],ps[i+1]) for i in range(0,len(ps)-1,2) if rng.random()<.9];u=make(kinds,es);h=canon(u)
            if h in seen:continue
            seen.add(h);v=clone(u);seq=[]
            for _ in range(48):
                if not v.active_pairs() or len(v.agents)>64:break
                p=rng.choice(v.active_pairs());v.rewrite(*p);seq.append(p)
            a=defer(u.state(),seq);stats.update(a['counts']);stats['cases']+=1;stats['native_steps']+=len(seq);stats['deferred_steps']+=len(a['binary_pairs']);rows.append(dict(n=n,initial=u.state(),pairs=seq,counts=a['counts'],original_end=a['original_end'],deferred_end=a['deferred_end'],binary_end=a['binary_end'],original_binary_end=a['original_binary_end']))
    return dict(stats=dict(stats),rows=rows)

if __name__=='__main__':
    import sys
    f={'local':local_audit,'small':small_run,'random':random_run}[sys.argv[1]];r=f();write('g105_'+sys.argv[1]+'.json',r);print(r.get('stats',r) if 'rows' not in r else r['stats'],flush=True)
