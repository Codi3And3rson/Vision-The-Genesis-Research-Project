"""Alternating saturation, DAG-biased synthesis and dual macro audit."""
from g108_paths import *
from g106_macro import read,write,audit,generate
from g104_defects import defect
from g107_frozen import ann_normal
from g064_recurrence import rooted
import random


def saturate(u,phases=128,pop=256,first=0):
    v=clone(u);seen={};pairs=[];stats=Counter();peak=len(v.agents);start=v.state()
    for phase in range(phases):
        c=mixed_cycle(v)
        if c:return dict(status='flow_growth',initial=start,pairs=pairs,terminal=v.state(),cycle=c,stats=dict(stats),peak=peak)
        k=((phase+first)%2,canon(v))
        if k in seen:return dict(status='cycle_free_return',initial=start,pairs=pairs,terminal=v.state(),period_start=seen[k],stats=dict(stats),peak=peak)
        seen[k]=len(pairs)
        if not v.active_pairs():return dict(status='terminal',initial=start,pairs=pairs,terminal=v.state(),stats=dict(stats),peak=peak)
        f,_=frozen(v)
        if (phase+first)%2==0:
            predicted=profile(v)[0];stats['mixed_phases']+=1
            if predicted['peak']>pop:break
            r=normalize(v,steps=predicted['steps']+1,pop=pop,check=False);assert r['status']=='mixed_normal' and len(r['pairs'])==predicted['steps']
            v=clone(r['terminal']);pairs+=r['pairs'];stats['mixed_steps']+=len(r['pairs']);peak=max(peak,len(v.agents))
        else:
            v,ps,exposure=ann_normal(v);pairs+=ps;stats['ann_phases']+=1;stats['ann_steps']+=len(ps)
            if exposure is not None:assert mixed_cycle(v)
        stats['new_frozen']+=len(frozen(v)[0]-f)
    return dict(status='budget',initial=start,pairs=pairs,terminal=v.state(),stats=dict(stats),peak=peak)


def dag_generate(n,attempts,seed):
    rng=random.Random(seed);seen=set()
    for i in range(attempts):
        u=Universe(capacity=8192,fuel=1000000)
        ks=['gamma']*(n//2)+['delta']*(n-n//2) if i%2==0 else [rng.choice(('gamma','delta')) for _ in range(n)]
        rng.shuffle(ks)
        for k in ks:u.new_agent(k)
        # Directed wires respect the numeric topological order; remaining
        # same-sign wires introduce defects without introducing directed cycles.
        plus=[(a,p) for a in u.agents for p in range(3) if sign(u.agents[a],p)==1]
        minus=[(a,p) for a in u.agents for p in range(3) if sign(u.agents[a],p)==-1]
        rng.shuffle(plus);rng.shuffle(minus);density=(.35,.55,.8,1.)[i%4]
        for p in plus[:]:
            qs=[q for q in minus if q[0]>p[0]]
            if qs and rng.random()<density:
                q=rng.choice(qs);u.connect(p,q);plus.remove(p);minus.remove(q)
        for fs in (plus,minus):
            rng.shuffle(fs);m=len(fs)//2 if i%3 else rng.randrange(len(fs)//2+1)
            for a,b in zip(fs[:2*m:2],fs[1:2*m:2]):u.connect(a,b)
        if not u.active_pairs() or 0 in defect(u)[0] or len(rooted(u,1)[1])!=n:continue
        assert not mixed_cycle(u) and not frozen(u)[0]
        k=canon(u)
        if k not in seen:seen.add(k);yield u


def run(n,attempts):
    rows=[];c=Counter();st=Counter();hist=Counter()
    for u in dag_generate(n,attempts,108000+n):
        r=saturate(u);c[r['status']]+=1;st.update(r['stats']);hist[(r['status'],len(r['pairs']))]+=1;rows.append(r)
    return dict(n=n,attempts=attempts,counts=dict(c),stats=dict(st),hist=[list(k)+[v] for k,v in sorted(hist.items())],rows=rows)


def dual(u,limit=1000,pop=256):
    """Annihilation-normal graph: normalize A, then each M, then normalize A.
    Not a peak-population certificate. Tests persistent mixed-cycle reachability.
    """
    v,ps,_=ann_normal(u);q=[v];seen={canon(v)};c=Counter();ends=set();peak=len(u.agents);growth=False
    for v in q:
        c['states']+=1;growth|=bool(mixed_cycle(v))
        if growth:return dict(status='flow_growth',stats=dict(c),peak=peak)
        if not v.active_pairs():ends.add(canon(v))
        for p in v.active_pairs():
            w=clone(v);assert w.rewrite(*p)=='gamma-delta';peak=max(peak,len(w.agents));c['edges']+=1
            if len(w.agents)>pop:return dict(status='budget',stats=dict(c),peak=peak)
            w,ps,_=ann_normal(w);c['ann_steps']+=len(ps);k=canon(w)
            if k not in seen:
                seen.add(k);q.append(w)
                if len(q)>limit:return dict(status='budget',stats=dict(c),peak=peak)
    return dict(status='terminal' if ends else 'closed_active',stats=dict(c),peak=peak,ends=len(ends))

if __name__=='__main__':
    import sys
    n=int(sys.argv[1]);r=run(n,int(sys.argv[2]));write(f'g108_dag_{n}.json',r);print(n,r['counts'],r['stats'],flush=True)
