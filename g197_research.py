"""G-197: persistent-sibling conditioned recovery, causal horizon and ledger pruning."""
from g196_research import *
from functools import lru_cache

def cases():
    profiles=read('g196_profiles.json')['rows'];audit=read('g196_audit.json');out=[]
    for o in audit['occurrences']:
        bs=[audit['branches'][i] for i in o['branches']]
        if not any(b['status'] in ('renewing','nonempty_normal') for b in bs):continue
        assert sum(b['status']=='unresolved' for b in bs)==1
        r=profiles[o['profile']];u=Universe.from_state(r['initial']);pos=0;rounds=[]
        while pos<o['step']:
            ps=u.active_pairs();n=min(len(ps),o['step']-pos);assert [list(p) for p in ps[:n]]==r['trace'][pos:pos+n]
            for p in ps[:n]:u.rewrite(*p)
            pos+=n;rounds.append(pos)
        cs=components(u);assert len(cs)==2
        a=next(b for b in bs if b['status']=='unresolved');d=next(b for b in bs if b['status']!='unresolved')
        ai=next(c for c in cs if mapping(ready(a['initial']),component(u,c)));di=next(c for c in cs if c!=ai)
        assert mapping(ready(d['initial']),component(u,di))
        out.append(dict(profile=o['profile'],step=pos,parent=r['initial'],split_trace=r['trace'][:pos],split_rounds=rounds,split_state=u.state(),branch=a['index'],sibling=d['index'],sibling_status=d['status'],A=ready(component(u,ai).state()).state(),D=ready(component(u,di).state()).state(),sibling_certificate=d))
    return out

def fair_probe(A,split_rounds,roundcap=36,popcap=512):
    u=ready(A.state());start=u.state();t=[];rows=[];single=0;status='round_cap'
    for i in range(roundcap):
        ps=u.active_pairs()
        if not ps:status='normal';break
        if len(u.agents)+2*len(ps)>popcap:status='population_cap';break
        rules=Counter();splits=0
        for p in ps:
            n=len(components(u));rules[u.rewrite(*p)]+=1;t.append(list(p));splits+=max(0,len(components(u))-n)
        cs=components(u);rows.append(dict(end=len(t),sizes=sorted(map(len,cs)),rules=dict(rules),splits=splits))
        if len(cs)==1:single=i+1
    return dict(initial=start,trace=t,rows=rows,final=u.state(),status=status,last_single=single,excluded_through=max(-1,single-split_rounds))

@lru_cache(None)
def inv_lb(a,b):return balance(a,b,splits=0)

def component_bound(u,P,table):
    # Each disconnected component either supplies the sole target or goes extinct.
    cs=components(u);ts=species(P);pk=canon(P)
    if not cs:return INF
    ds=[];es=[]
    for ids in cs:
        v=component(u,ids);a=species(v)
        if not v.active_pairs():
            ds.append(0 if len(v.agents)==len(P.agents) and canon(v)==pk else INF);es.append(INF);continue
        ds.append(max(inv_lb(a,ts),min(table.get((a,False),INF),table.get((a,True),INF))))
        es.append(inv_lb(a,(0,0,0)))
    return min(d+sum(es[j] for j in range(len(cs)) if j!=i) for i,d in enumerate(ds))

def recover(A,P,depth=12,cap=240,mode='component'):
    root=ready(A.state());pk=canon(P);ts=species(P);table=relaxed_reverse(ts,depth,True);stats=Counter();key=canon(root);best={key:(root.state(),[])};q=deque([key]);hit=None
    def lb(u):
        if mode=='population':return abs(len(u.agents)-len(P.agents))//2
        return component_bound(u,P,table)
    while q:
        k=q.popleft();s,t=best[k];u=Universe.from_state(s);stats['expanded']+=1
        if k==pk:hit=dict(trace=t,final=s);break
        if len(t)>=depth:continue
        if lb(u)>depth-len(t):stats['root_pruned']+=1;continue
        for p in u.active_pairs():
            v=Universe.from_state(s);v.rewrite(*p);stats['native_trials']+=1;tt=t+[list(p)]
            if lb(v)>depth-len(tt):stats['pruned']+=1;continue
            kk=canon(v)
            if kk in best:continue
            if len(best)>=cap:stats['omitted']+=1;continue
            best[kk]=(v.state(),tt);q.append(kk)
    return dict(mode=mode,depth=depth,cap=cap,states=len(best),stats=dict(stats),status='hit' if hit is not None else 'capped' if stats['omitted'] else 'bounded_negative',hit=hit),best

def inverse_match(P,best,depth,second_cap=24):
    pk=canon(P);inv,st=invert(P);stats=Counter(st);hits=[];inventories={species(ready(s)) for s,t in best.values() if len(t)+1<=depth};inv2={species(ready(s)) for s,t in best.values() if len(t)+2<=depth};sample=[]
    def check(S,t):
        k=canon(S)
        if k not in best:return
        s,prefix=best[k]
        if len(prefix)+len(t)>depth:return
        v=Universe.from_state(s);trace=list(prefix);lift(v,S.state(),set(v.agents),t,trace);assert canon(v)==pk
        hits.append(dict(trace=trace,final=v.state(),suffix=len(t)))
    for k,(s,p,r) in inv.items():
        Q=ready(s);c=species(Q)
        if c in inventories:stats['inventory_admitted']+=1;check(Q,[p])
        else:stats['inventory_rejected']+=1
        pre=tuple(x-y for x,y in zip(c,(1,1,0)))
        if pre in inv2:sample.append((k,s,p))
    for k,s,p in sample[:second_cap]:
        Q=ready(s);stats['second_sampled']+=1
        for S,q in mixed_inverse(Q):
            if len(components(S))!=1:continue
            w=ready(S.state());assert w.rewrite(*q)=='gamma-delta' and canon(w)==k;t=[list(q)];lift(w,Q.state(),set(w.agents),[p],t);assert canon(w)==pk;stats['second_verified']+=1;check(S,t)
    stats['second_eligible']=len(sample)
    return dict(stats=dict(stats),hits=hits)

def verify_sibling(c):
    b=c['sibling_certificate'];v=Universe.from_state(c['split_state']);A=ready(c['A']);D=ready(c['D']);cs=components(v);ai=next(x for x in cs if mapping(A,component(v,x)));di=next(x for x in cs if x!=ai);assert mapping(D,component(v,di));t=[]
    _,di=lift(v,b['screen']['initial'],di,b['screen']['trace'],t)
    if b['recurrence']:
        rec=b['recurrence'];old=set(di);_,di=lift(v,rec['initial'],di,rec['trace'],t);assert not old&di and mapping(ready(rec['initial']),component(v,di))
    else:assert not component(v,di).active_pairs() and di
    assert mapping(A,component(v,ai)) and len(components(v))==2
    return dict(trace=t,final=v.state())

def run_case(c,i):
    A,P=ready(c['A']),ready(c['parent']);f=fair_probe(A,len(c['split_rounds']));s=verify_sibling(c)
    rr=[];best=None
    for mode in ('population','component'):
        x,best=recover(A,P,12,240,mode);rr.append(x)
    assert not (rr[0]['status']=='hit' and rr[1]['status']=='bounded_negative')
    x=inverse_match(P,best,12);assert not x['hits'] or rr[1]['status']!='bounded_negative'
    more=None
    if i<4:more,_=recover(A,P,16,500,'component')
    z=dict(case=c,fair=f,sibling=s,search=rr,inverse=x,expanded=more)
    print(c['profile'], 'fair',len(f['rows']),f['last_single'],f['excluded_through'],'search',[(y['status'],y['states'],y['stats'].get('native_trials',0)) for y in rr], 'inverse',len(x['hits']), 'expanded',more and more['status'],flush=True)
    return z

if __name__=='__main__':
    import sys
    cs=cases();a,b=map(int,sys.argv[1:3]);rows=[]
    for i in range(a,b):
        rows.append(run_case(cs[i],i));open(str(__import__('pathlib').Path(__import__('tempfile').gettempdir()) / ('g197_batch_%d.json'%a)),'w').write(json.dumps(dict(rows=rows),separators=(',',':'))+'\n')
