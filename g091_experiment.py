import json
from pathlib import Path
from g091_request import *
ROOT=Path(__file__).resolve().parent
@lru_cache(None)
def trees(n):
    if not n:return (F,)
    return ((E,) if n==1 else ())+tuple(R(t) for t in trees(n-1))+tuple(H(t) for t in trees(n-1))+tuple(D(l,r) for i in range(n) for l in trees(i) for r in trees(n-1-i))
def independent_count(events):
    es=tuple(events);bits={x:1<<i for i,x in enumerate(es)};deps=[sum(bits[d] for d in events[e]) for e in es];full=(1<<len(es))-1
    @lru_cache(None)
    def rec(mask):
        if mask==full:return 1
        return sum(rec(mask|1<<i) for i,d in enumerate(deps) if not mask>>i&1 and mask&d==d)
    return rec(0)
def checked(a):
    assert a['orders']>0 and not any(a[k] for k in ('unsafe','wrong','bounded')),a
    return a
def chain(n,tail=F):
    for _ in range(n):tail=R(tail)
    return tail
def experiment():
    small=[];prefix=[];controls=[];rng=Random(9101)
    for n in range(1,5):
        for t in trees(n):
            if not model(t)[4]:continue
            a=checked(audit(t));a['independent_orders']=independent_count(model(t)[0]);assert a['orders']==a['independent_orders'];small.append(a)
            if t[0]=='R' and t[1]!=F:
                b=checked(audit(t,retain=True,trace=t==R(D())));assert b['orders']==a['orders'];prefix.append(b)
                c=audit(t,control='bypass');assert not c['orders'] and c['unsafe'] and not c['bounded'];controls.append(c)
    print('small',len(small),'prefix',len(prefix),'controls',len(controls),flush=True)
    chains=[]
    for n in (1,2,4,8,16,32,64,128):
        t=chain(n,D(H(D()),F));a=checked(audit(t,trace=n in (1,16)));assert a['orders']==2**(n+1) and a['requests']==n and a['survivors']==1;chains.append(a)
    print('chains',len(chains),flush=True)
    large=[]
    for n in (8,16,32,64):
        t=F
        for i in range(n):
            shield=H(chain(rng.randint(1,3),D(E,D())))
            t=R(D(t,shield) if rng.randrange(2) else D(shield,t))
        runs=[run(t,seed=9102+i,mode=m,trace=n==8 and i==0) for i,m in enumerate(['cleanup_first','request_first']+['random']*4)]
        assert all(a['requests']==n and a['survivors']==1 and a['initial_agents']+a['births']-a['consumed']==a['final_agents'] for a in runs)
        large.append(dict(n=n,tree=t,runs=runs));print('large',n,runs[0]['rewrites'],flush=True)
    result=dict(objective='G-091',small=small,retention_prefix=prefix,controls=controls,chains=chains,large=large,runtime_host_graph_edits=0)
    (ROOT/'g091_results.json').write_text(json.dumps(result,indent=2)+'\n')
    from g086_cleanup import audit as service
    inherited=[]
    for n in (1,2,4,8,16):
        a=service(n,trace=False);assert a['counts']=={'strict':33440**n};inherited.append({k:v for k,v in a.items() if k in ('n','counts','states','peak')})
    result['inherited_service']=inherited
    return result
if __name__=='__main__':
    d=experiment();(ROOT/'g091_results.json').write_text(json.dumps(d,indent=2)+'\n')
    for k in ('small','retention_prefix','controls','chains'):
        rows=d[k];print(k,len(rows), 'states',sum(a['states'] for a in rows),'orders',sum(a['orders'] for a in rows),'unsafe',sum(a['unsafe'] for a in rows),flush=True)
    print('inherited',d['inherited_service'])
