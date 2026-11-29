"""Alternative-phase and mixed-age direct searches, explicitly bounded."""
from g161_search import *

def alternate():
    z=load('g161_search.json');d=clone(load('g161_phase.json')['min_witness']['state']);tc=target_classes(d);rng=random.Random(161921);a=[r for r in z['rows'] if r['stats'].get('closures')];b=[r for r in z['rows'] if r['stats']['states']>1 and not r['stats'].get('closures')];cases=a+rng.sample(b,400);total=collections.Counter();rows=[]
    for r in cases:
        q=clone(r['root']);w=tuple(map(tuple,r['mark']));c=tuple(r['classes']);z=search(q,w,d,c,tc[c],cap=120);total.update(z['stats']);total.update(cases=1,complete=z['complete'],hits=len(z['hits']));rows.append(dict(root=r['root'],mark=r['mark'],classes=c,**z))
    return dict(totals=dict(total),rows=rows,seed=161921,cap=120)

def direct_search(u,d,cap):
    # No donor protection; allow any age composition. Compare exact final
    # product topology after required ledger. Include all components in match.
    goal=tuple(sorted(canon(u)+canon(d)));N=len(u.agents);cost=phi(d);M=(cost+len(d.agents)//2)//2;G=(M-sum(x=='gamma' for x in d.agents.values()))//2;A=(M-sum(x=='delta' for x in d.agents.values()))//2;budgets=((M,G,A,0),(M+2,G+1,A+1,1));stats=collections.Counter();memo=set();hits=[]
    def dfs(v,m,g,a,k,tr,p):
        if stats['states']>=cap:stats['capped_branches']+=1;return
        cv=canon(v);key=(cv,m,g,a,k)
        if key in memo:stats['memo_hits']+=1;return
        memo.add(key);stats['states']+=1
        if (m,g,a,k) in budgets:
            L=len(tr);stats[f'ledger_{L}']+=1
            if len(cv)>1:stats['split_endpoints']+=1
            if cv==goal:hits.append(dict(trace=tr,final=v.state()));stats['hits']+=1
            if L==cost+4:return
        for pair in v.active_pairs():
            x,y=[v.agents[z] for z in pair];nm=m+int(x!=y);ng=g+int(x==y=='gamma');na=a+int(x==y=='delta')
            if nm>M+2 or ng>G+1 or na>A+1:continue
            w=clone(v);w.rewrite(*pair);stats['native_trials']+=1;np=phi(w);nk=k+(1-(np-p))//4
            if nk>1:stats['defect_rejected']+=1;continue
            dfs(w,nm,ng,na,nk,tr+[pair],np)
    dfs(u,0,0,0,0,[],phi(u));return dict(stats=dict(stats),hits=hits,complete=not stats['capped_branches'])

def direct():
    rng=random.Random(161922);d=clone(load('g136_cores.json')['rows'][2]['min_state']);alt=clone(load('g161_phase.json')['min_witness']['state']);stats=collections.Counter();rows=[];seen=set()
    for n in (4,6,8,12,16,24):
        for i in range(40):
            u=random_root(rng,n)
            if len(components(u))!=1:continue
            k=canon(u)
            if k in seen:continue
            seen.add(k);u.capacity=10000;u.fuel=1000000
            for label,target in [('minimum_population',d),('lower_potential_phase',alt)]:
                z=direct_search(u,target,cap=160);stats.update(z['stats']);stats.update(cases=1,complete=z['complete']);rows.append(dict(root=u.state(),target=label,**z))
    return dict(totals=dict(stats),rows=rows,seed=161922,cap=160)
if __name__=='__main__':
    a=alternate();save('g161_alternate.json',a);print('alternate',a['totals'],flush=True);b=direct();save('g161_direct.json',b);print('direct',b['totals'],flush=True)
