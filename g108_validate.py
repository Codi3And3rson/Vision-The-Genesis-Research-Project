"""Independent native replay, exact dual quotient comparisons and path tests."""
from g108_dynamics import *
from g106_flow import cycle_step,cycle_check,literal_inversion
from g096_closure import enumerate_small
from g064_recurrence import matchings
from g106_verify import complete
from collections import Counter
from pathlib import Path


def path_check(u,c):
    r=profile(u);c['graphs']+=1
    if r is None:c['cycle']+=1;return
    st,v,*_=r;z=verify(u);assert z.get('verified')
    c['verified']+=1;c['native_mixed_steps']+=st['steps'];c['paths']+=st['paths'];c['frozen_graphs']+=bool(st['frozen']);c['frozen_agents']+=st['frozen'];c['max_steps']=max(c['max_steps'],st['steps']);c['max_paths']=max(c['max_paths'],st['paths']);c['max_peak']=max(c['max_peak'],st['peak'])
    assert literal_inversion(v)[1]==st['paths'];c['literal_counts']+=1


def small():
    c=Counter()
    for n in (2,3,4):
        for u in enumerate_small(n):
            if 'epsilon' not in u.agents.values():path_check(u,c)
    return dict(c)


def replay():
    c=Counter();classes=Counter();examples=[];seen=set();maxlen=0
    for n in (6,8,10,12,16,24):
        for r in read(f'g108_dag_{n}.json')['rows']:
            u=clone(r['initial']);k=canon(u);assert k not in seen;seen.add(k);assert not mixed_cycle(u) and not frozen(u)[0]
            c['records']+=1;classes[r['status']]+=1;v=clone(u);rng=random.Random(1080+n+c['records']);peak=len(v.agents)
            for p in r['pairs']:
                p=tuple(p);rule=v.rewrite(*p);c['native_prefix']+=1;peak=max(peak,len(v.agents))
            assert v.agents==clone(r['terminal']).agents and v.wires==clone(r['terminal']).wires and peak==r['peak']
            if r['status']=='terminal':assert not v.active_pairs()
            else:
                assert r['status']=='flow_growth';cy=[(tuple(p),tuple(q)) for p,q in r['cycle']];cycle_check(v,cy);N=len(v.agents)
                for _ in range(8):cy,_=cycle_step(v,cy);c['growth_rewrites']+=1
                assert len(v.agents)==N+16
            # Verify direct path normalization on every initial graph; additionally
            # replay both saturation phases, checking direct form at every M phase.
            v=clone(u);i=0;phase=0
            while v.active_pairs() and not mixed_cycle(v):
                if phase%2==0:
                    st=profile(v)[0];d=direct(v);pairs=mixed_pairs(v);count=0
                    while pairs:
                        p=rng.choice(pairs);v.rewrite(*p);count+=1;pairs=mixed_pairs(v)
                    assert count==st['steps'] and canon(v)==canon(clone(d['terminal']));c['alternative_mixed_phases']+=1;c['alternative_mixed_steps']+=count;c['path_counts']+=st['paths'];c['max_phase_steps']=max(c['max_phase_steps'],count)
                else:
                    while True:
                        ps=[p for p in v.active_pairs() if v.agents[p[0]]==v.agents[p[1]]]
                        if not ps:break
                        v.rewrite(*rng.choice(ps));c['alternative_ann_steps']+=1
                    c['alternative_ann_phases']+=1
                phase+=1
            assert (not v.active_pairs())==(r['status']=='terminal')
            if r['status']=='terminal':assert canon(v)==canon(clone(r['terminal']))
            else:assert mixed_cycle(v)
    return dict(stats=dict(c),classes=dict(classes))


def full_dual(u,kind,limit=20000):
    # Full, M-normal, or A-normal quotient with exact endpoint ranges.
    def norm(v):
        if kind=='A':return ann_normal(v)[0]
        if kind=='M':
            w=direct(v);assert w and w['status']=='mixed_normal';return clone(w['terminal'])
        return v
    v=norm(clone(u));q=[v];seen={canon(v)};ends=set();c=Counter();lo=hi=len(v.agents)
    for v in q:
        if len(q)>limit:return None
        assert not mixed_cycle(v);c['states']+=1;lo=min(lo,len(v.agents));hi=max(hi,len(v.agents))
        ps=v.active_pairs()
        if not ps:ends.add(canon(v))
        for p in ps:
            w=clone(v);w.rewrite(*p);w=norm(w);c['edges']+=1;k=canon(w)
            if k not in seen:seen.add(k);q.append(w)
    assert len(ends)==1
    return dict(**c,lo=lo,hi=hi,normal=repr(next(iter(ends))))


def compare():
    c=Counter();rows=[];example=None
    for i,r in enumerate(read('g106_small.json')['rows']):
        if r['status']!='terminal':continue
        u=clone(r['initial']);f=full_dual(u,'full');m=full_dual(u,'M');a=full_dual(u,'A');assert f and m and a
        assert f['normal']==a['normal']==m['normal'] and f['hi']==m['hi'] and f['lo']==a['lo']
        for k,x in [('full',f),('M',m),('A',a)]:c[k+'_states']+=x['states'];c[k+'_edges']+=x.get('edges',0)
        c['graphs']+=1;c['A_underestimates_peak']+=a['hi']<f['hi'];c['M_overestimates_min']+=m['lo']>f['lo'];c['max_peak']=max(c['max_peak'],f['hi'])
        if example is None and a['hi']<f['hi']:example=dict(initial=u.state(),full=f,M=m,A=a)
        rows.append(dict(index=i,full={k:v for k,v in f.items() if k!='normal'},M={k:v for k,v in m.items() if k!='normal'},A={k:v for k,v in a.items() if k!='normal'}))
    return dict(stats=dict(c),rows=rows,example=example)


def diamonds(k):
    u=Universe(capacity=8192,fuel=1000000);last=None
    for _ in range(k):
        d=u.new_agent('delta');g=u.new_agent('gamma');u.connect((d,1),(g,1));u.connect((d,2),(g,2))
        if last:u.connect((last,0),(d,0))
        last=g
    return u


def scaling():
    rows=[]
    for k in list(range(1,13))+[16,24,32]:
        u=diamonds(k);st=profile(u)[0];assert st['paths']==2**k and st['peak']==2*(2**k-1) and st['steps']==2**k-1-k
        status='count_only'
        if k<=12:
            w=direct(u);assert w['status']=='mixed_normal';status='constructed'
        if k<=8:
            z=normalize(u,steps=st['steps']+1,pop=8192,check=False);assert z['status']=='mixed_normal' and len(z['pairs'])==st['steps'] and canon(clone(z['terminal']))==canon(clone(w['terminal']));status='native_verified'
        rows.append(dict(k=k,initial=2*k,**st,status=status))
    return rows

if __name__=='__main__':
    import sys
    name=sys.argv[1];r=globals()[name]();write(f'g108_{name}.json',r);print(name,r if name in ('small','scaling') else r['stats'],flush=True)
