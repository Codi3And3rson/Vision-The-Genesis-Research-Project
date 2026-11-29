"""Ledger-first inverse synthesis; all witnesses replay forward."""
from g176_ledger import *
from g165_research import ledger_trace
from g164_search import stitch
from g164_research import inverse_mixed,inverse_ann
from g162_multicut import ledger as daughter_ledger

def synthesize(row,seed):
    rng=random.Random(seed);end=clone(row['trials'][0]['final']);D=clone(row['donor']);O=set(D.agents)
    K=row['k'];q=daughter_ledger(D,K)[:3];u=clone(end);log=[]
    def admit(v,p,rule,k):
        nonlocal u
        w=clone(v);assert w.rewrite(*p)==rule and canon(w)==canon(u)
        assert 1+phi(v)-phi(w)==4*k
        log.append((v.state(),p,u.state()));u=v
    for _ in range(q[0]):
        bs=sorted(b for b in blocks(u) if not set(b)&O);assert bs
        v,p=inverse_mixed(u,rng.choice(bs));admit(v,p,'gamma-delta',0)
    rules=['gamma']*q[1]+['delta']*q[2];rng.shuffle(rules)
    defect_index=rng.randrange(len(rules)) if K else -1
    for i,sp in enumerate(rules):
        k=int(i==defect_index);c=int(sp=='delta');ws=wires(u);good={e:all(cls(u,p)==1-c for p in e) for e in ws}
        pairs=[(e,f) for e in ws for f in ws if e!=f and 2-int(good[e])-int(good[f])==k and (i or ((e[0][0] in O)!=(f[0][0] in O)))]
        if not pairs:return None
        e,f=rng.choice(pairs);e=e if rng.randrange(2) else e[::-1];f=f if rng.randrange(2) else f[::-1]
        v,p=inverse_ann(u,sp,e,f);admit(v,p,sp+'-'+sp,k)
    P=u
    if len(components(P))!=1:return None
    final,trace=stitch(P,log);assert canon(final)==canon(end)
    v,counts,k=ledger_trace(P,trace);assert canon(v)==canon(end) and counts==q and k==K
    assert quota(P,product(P,D)[0],K)==q
    parts=[sub(v,g) for g in components(v)];ds=[a for a in parts if canon(a)==canon(D)];assert len(ds)==1 and len(parts)==2
    rem=next(a for a in parts if a is not ds[0]);assert len(rem.agents)==len(P.agents) and phi(rem)==phi(P)
    daughter=ds[0];original=set(daughter.agents);dt=[];lo=hi=len(original)
    for _ in range(128):
        p=rng.choice(daughter.active_pairs());daughter.rewrite(*p);dt.append(p);lo=min(lo,len(daughter.agents));hi=max(hi,len(daughter.agents));assert len(components(daughter))==1 and 12<=len(daughter.agents)<=52
    assert not original&set(daughter.agents)
    return dict(seed=seed,K=K,quota=q,root=P.state(),trace=trace,final=v.state(),daughter_ids=sorted(original),continuation=dt,continuation_final=daughter.state(),range=[lo,hi],returning=canon(rem)==canon(P),inverse_steps=len(log))

def search(C,K,policy,seed,budget=81):
    """Equal attempted partition evaluations; all unresolved partitions retained."""
    rng=random.Random(seed);d=demand(C);groups=[(m,d[k]) for m,_,k in C.g if k in d];front=[];seen=set();stats=collections.Counter();best=sum(d.values())+1;witness=None
    def add(y,n):
        nonlocal best,witness
        stats['attempts']+=1
        for i in bits(y):y|=C.cl[i]
        for i in bits(n):n|=C.desc[i]
        if y&n or (y,n) in seen:return
        seen.add((y,n));c=C.h.counts(y);maximum=C.h.counts(C.all&~n)
        if any(a>q or b<q for a,b,q in zip(c,maximum,C.q)):stats['quota_prunes']+=1;return
        stats['defect_evaluations']+=1;k=C.o.defect(y)
        if k>K or K-k>2*(C.q[1]+C.q[2]-c[1]-c[2]):stats['defect_prunes']+=1;return
        if c==C.q:
            if k==K:
                stats['ledger_hits']+=1;v=loss(C,y,d)
                if v<best:best=v;witness=y
            return
        possible=C.ta
        for i in bits(y):possible&=~C.forb[i]
        for i in bits(n):possible&=~C.req[i]
        for j in bits(possible):
            r,f=C.terms[j]
            if any(a>b for a,b in zip(C.h.counts(y|r),C.q)):possible&=~(1<<j)
        lo=sum(max(0,v-(m&possible).bit_count()) for m,v in groups)
        if lo<best and C.all&~(y|n):front.append((lo,loss(C,y,d),y,n))
    add(0,0)
    while front and stats['attempts']+2<=budget:
        front=[x for x in front if x[0]<best]
        if not front:break
        mode=policy if policy!='hybrid' else ('proof' if stats['nodes']%2==0 else 'witness')
        if mode=='proof':idx=min(range(len(front)),key=lambda i:(front[i][0],front[i][1],-front[i][2].bit_count(),i))
        elif mode=='witness':idx=min(range(len(front)),key=lambda i:(-front[i][2].bit_count(),front[i][1],front[i][0],i))
        else:idx=rng.randrange(len(front))
        lo,val,y,n=front.pop(idx);stats['nodes']+=1;left=C.all&~(y|n);c=C.h.counts(y);mx=C.h.counts(C.all&~n)
        candidates=[i for i in bits(left) if c[C.h.events[i]['rule']]<C.q[C.h.events[i]['rule']]]
        if not candidates:continue
        if mode=='random':i=rng.choice(candidates)
        elif mode=='proof':i=min(candidates,key=lambda i:(mx[C.h.events[i]['rule']]-C.q[C.h.events[i]['rule']],-(C.desc[i]&left).bit_count(),i))
        else:i=min(candidates,key=lambda i:(-(C.cl[i]&left).bit_count(),-(C.desc[i]&left).bit_count(),i))
        add(y|1<<i,n);add(y,n|1<<i)
    lower=min([best]+[x[0] for x in front]);remaining=sum(x[0]<best for x in front)
    return dict(lower=lower if witness is not None or remaining else None,upper=best if witness is not None else None,mask=witness,complete=not remaining,stats=dict(stats),budget=budget)

def run():
    sources=load('g162_controls.json')['rows'];rows=[];seen=set();states,_=phase_states();D=clone(states[31]);hold=clone(states[25])
    for K in (0,1):
        pool=[r for r in sources if r['k']==K]
        for i in range(6):
            source=pool[i*len(pool)//6]
            for retry in range(30):
                z=synthesize(source,177000+1000*K+100*i+retry)
                if z is not None and canon(clone(z['root'])) not in seen:break
            else:raise RuntimeError('synthesis exhausted')
            P=clone(z['root']);seen.add(canon(P));T,_=product(P,D);C=Constraints(P,T,K)
            z['source_seed']=source['seed'];z['synthesis_attempts']=retry+1
            z['endpoint']=C.solve(P,T,K,2000)
            H,_=product(P,hold);z['heldout']=Constraints(P,H,K).solve(P,H,K,2000)
            z['policies']={}
            for policy in ('proof','witness','hybrid','random'):
                a=search(C,K,policy,17700+i+100*K,81)
                if a['mask'] is not None:check(C,P,K,a)
                z['policies'][policy]=a
            rows.append(z);save('g177_results.json',dict(rows=rows));print(K,i,len(P.agents),C.n,z['returning'],z['endpoint']['complete'],z['heldout']['complete'],[(p,a['upper'],a['stats']['attempts']) for p,a in z['policies'].items()],flush=True)
    return rows
if __name__=='__main__':run()
