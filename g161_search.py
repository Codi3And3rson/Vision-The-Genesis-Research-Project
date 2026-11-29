"""Exact defect-budget search on single-cut all-older donor bypass graphs."""
from g160_closure import *
from g064_recurrence import rooted

def cls(u,p):
    a,i=p;return int((u.agents[a]=='gamma')==(i==0))
def phi(u):
    assert len(u.wires)==3*len(u.agents)
    return len(u.agents)//2+2*sum(cls(u,a)==cls(u,b) for a,b in wires(u))
def correction(u,w,c):
    if w is None:return 0
    x,y=[cls(u,p) for p in w];a,b=c
    return 2*(int(x==a)+int(y==b)-int(x==y)-int(a==b))
def moved(u,p,w):
    if w is None:return 'closed',None
    if not any(a in p for a,i in w):return 'live',w
    if u.agents[p[0]]!=u.agents[p[1]] or any(a in p and i==0 for a,i in w):return 'invalid',None
    a,b=p;sp={}
    for i in (1,2):
        x=(a,i);y=(b,3-i if u.agents[a]=='gamma' else i);sp[x]=y;sp[y]=x
    ends=[]
    for start in w:
        x=start;seen=set()
        while x[0] in p:
            assert x not in seen;seen.add(x);x=sp[x]
            if x in w:return 'closed',None
            x=u.wires[x]
        ends.append(x)
    return 'live',tuple(ends)
def key(u,w):
    if w is None:return canon(u)
    k,order=rooted(u,w[0][0]);mp={x:i for i,x in enumerate(order)};other=set(u.agents)-set(order)
    return (k,tuple((mp[x],i) for x,i in w),canon(sub(u,other)) if other else ())
def target_classes(d):
    out=collections.defaultdict(list)
    for e in wires(d):
        for f in (False,True):
            x,y=e[::-1] if f else e;out[(cls(d,x),cls(d,y))].append((e,f))
    return out

def search(q,w,d,c,targets,cap=120):
    s=collections.Counter();seen=set();examples=[];hits=[];target_codes=None;cost=phi(d);initial_phi=phi(q)+cost+correction(q,w,c)
    M=(cost+len(d.agents)//2)//2;G=(M-sum(x=='gamma' for x in d.agents.values()))//2;A=(M-sum(x=='delta' for x in d.agents.values()))//2
    assert M+G+A==cost;limits=(M+2,G+1,A+1);budgets=((M,G,A,0),(M+2,G+1,A+1,1));maxlen=cost+4
    def dfs(u,mark,m,g,a,defect,trace,pot):
        nonlocal target_codes
        if s['states']>=cap:s['capped_branches']+=1;return
        if mark is not None and any(i==0 for x,i in mark):s['principal_lock']+=1;return
        if mark is not None and defect==1 and not (u.agents[mark[0][0]]==u.agents[mark[1][0]] and c[0]==c[1]==1-cls(u,mark[0])==1-cls(u,mark[1])):
            s['unclosable']+=1;return
        k=(m,g,a,defect,mark is None,key(u,mark))
        if k in seen:s['memo_hits']+=1;return
        seen.add(k);s['states']+=1
        if (m,g,a,defect) in budgets:
            L=len(trace);s[f'ledger_{L}']+=1
            if mark is None:
                s[f'closed_{L}']+=1;assert pot-initial_phi==cost
                if target_codes is None:
                    target_codes={}
                    for e,f in targets:
                        p,*_=lift(q,d,w,e,f);target_codes.setdefault(canon(p),(e,f))
                co=canon(u)
                if co in target_codes:
                    e,f=target_codes[co];r=replay(q,d,w,e,trace,f);assert r['return_mapping'];hits.append(r)
                if len(examples)<2:examples.append(dict(trace=trace,final=u.state(),budget=L))
            if L==maxlen:return
        if len(trace)>=maxlen:return
        for p in u.active_pairs():
            x,y=(u.agents[i] for i in p);mix=x!=y;ng=g+int(x==y=='gamma');na=a+int(x==y=='delta');nm=m+int(mix)
            if any(x>y for x,y in zip((nm,ng,na),limits)):continue
            status,nw=moved(u,p,mark)
            if status=='invalid':s['strand_rejected']+=1;continue
            v=clone(u);v.rewrite(*p);s['native_trials']+=1
            pv=phi(v)+phi(d)+correction(v,nw,c);gain=pv-pot
            assert gain in (1,-3,-7),(gain,p,mark,nw)
            nd=defect+(1-gain)//4
            if nd>1:s['defect_rejected']+=1;continue
            if nw is None and mark is not None:s['closures']+=1
            s['admitted_steps']+=1;dfs(v,nw,nm,ng,na,nd,trace+[p],pv)
    dfs(q,w,0,0,0,0,[],initial_phi)
    return dict(stats=dict(s),examples=examples,hits=hits,complete=not s['capped_branches'])

def run():
    d=clone(load('g136_cores.json')['rows'][2]['min_state']);tc=target_classes(d);rows=[];total=collections.Counter();rng=random.Random(161001)
    roots=itertools.chain(roots4(),((n,random_root(rng,n)) for n in (6,8,10,12) for _ in range(20)))
    seen=set();rootcounts=collections.Counter()
    for n,q in roots:
        if len(components(q))!=1:continue
        k=canon(q)
        if k in seen:continue
        seen.add(k);rootcounts[n]+=1;q.capacity=10000;q.fuel=1000000
        for w in wires(q):
            if any(i==0 for x,i in w):continue
            for c,es in tc.items():
                z=search(q,w,d,c,es,cap=100 if n<=4 else 150)
                total.update(z['stats']);total['cases']+=1;total['complete']+=z['complete'];total['hits']+=len(z['hits'])
                rows.append(dict(n=n,root=q.state(),mark=w,classes=c,**z))
        if rootcounts[n]%300==0:print('progress',n,rootcounts[n],dict(total),flush=True)
    return dict(rootcounts=dict(rootcounts),totals=dict(total),rows=rows,cap_small=100,cap_large=150,seed=161001)
if __name__=='__main__':
    z=run();save('g161_search.json',z);print(z['rootcounts'],z['totals'],flush=True)
