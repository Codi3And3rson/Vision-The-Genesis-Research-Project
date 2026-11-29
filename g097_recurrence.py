"""Examine newly observed recurrent entry states; larger induced-patch search."""
from g097_synthesis import *
from g097_subnets import connected_patches,find_small,certificate
from g096_pumping import embedding

def entries():
    for i,r in enumerate(load('g097_deep_results.json')['rows']):
        if r['status']!='step_bound':continue
        u=Universe.from_state(r['initial']);u.capacity=258;u.fuel=1000000
        states=[u.state()];seen={canon(u):0}
        for j,p in enumerate(r['prefix'],1):
            u.rewrite(*p);k=canon(u)
            if k in seen:
                a=seen[k];yield dict(index=i,initial=r['initial'],prefix=r['prefix'][:a],entry=states[a],period=r['prefix'][a:j],terminal=u.state());break
            seen[k]=j;states.append(u.state())

def search_patches(u,maximum=7,steps=20,budget=400,cache=None):
    if cache is None:cache=set()
    counts=Counter()
    for ids in connected_patches(u,maximum):
        p=induced(u,ids);k=canon(p)
        if k in cache:continue
        if counts['patches']>=budget:break
        counts['patches']+=1
        for mode in ('mixed','cleanup'):
            v=Universe.from_state(p.state());v.capacity=128;v.fuel=1000;seq=[]
            for _ in range(steps):
                pairs=v.active_pairs()
                if not pairs:break
                a=min(pairs,key=lambda q:(({v.agents[x] for x in q}=={'gamma','delta'})==(mode=='cleanup'),q));v.rewrite(*a);seq.append(a);counts['rewrites']+=1
                if len(v.agents)>len(ids):
                    m=embedding(p,v)
                    if m:
                        return dict(status='pump',patch=p.state(),pairs=seq,mapping=m,increment=len(v.agents)-len(ids),counts=dict(counts))
        cache.add(k)
    return dict(status='unresolved',counts=dict(counts))

def run():
    out=[];counts=Counter();cache=set()
    for r in entries():
        u=Universe.from_state(r['entry']);u.capacity=512;u.fuel=1000000
        a=audit(u.state(),bound=32,limit=300);r['audit']=a
        w=None;pre=[]
        if a['status'] not in ('quiescent','directed_growth','embedded_growth','closed_recurrent','closed_nonquiescent'):
            for q in [None]+r['period'][:8]:
                if q is not None:u.rewrite(*q);pre.append(q)
                w=search_patches(u,maximum=7,steps=20,budget=250,cache=cache)
                if w['status']=='pump':
                    w['prefix']=pre;w['context']=u.state();w['replay']=replay(u,w['patch'],w['pairs'],8);break
            r['larger_patch']=w
        status='larger_pump' if w and w['status']=='pump' else a['status'];counts[status]+=1;r['status']=status;out.append(r)
        print(r['index'],status,a['states'],a['peak'],w and w['counts'],flush=True)
    return dict(counts=dict(counts),rows=out)
if __name__=='__main__':save('g097_recurrence_results.json',run())
