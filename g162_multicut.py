"""Physical protected-donor search and native multicuts at the exact ledgers."""
from g161_search import *
from g143_guard import insert
from g160_closure import graft_many

def ledger(d,k):
    h=[sum(cls(d,a)==cls(d,b)==i for a,b in wires(d)) for i in (0,1)]
    g=h[1]+k;a=h[0]+k;m=phi(d)+4*k-g-a
    assert m-2*g==sum(s=='gamma' for s in d.agents.values())
    assert m-2*a==sum(s=='delta' for s in d.agents.values())
    return m,g,a,k

def build(d,k,cuts,cross,seed):
    rng=random.Random(seed);m,g,a,_=ledger(d,k);groups=collections.defaultdict(list)
    for e in wires(d):groups[cls(d,e[0]) if cls(d,e[0])==cls(d,e[1]) else 2].append(e)
    # One -3 gamma guard can close a cross-class daughter edge and a B-B shell edge.
    goodg=g-k;gooda=a;chosen=[]
    for _ in range(500):
        chosen=rng.sample(groups[2],cross)+rng.sample(groups[0]+groups[1],cuts-cross)
        ca=sum(e in groups[0] for e in chosen);cb=sum(e in groups[1] for e in chosen)
        if ca<=gooda and cb<=goodg:break
    else:raise AssertionError('cut selection')
    demandA=2*gooda-ca+(k-cross);demandB=2*goodg-cb+k
    h=max(demandA,demandB);assert h<=m
    while True:
        q=Universe(capacity=10000,fuel=1000000);mix=[];A=[];B=[]
        for _ in range(m):
            x=q.new_agent('gamma');y=q.new_agent('delta');q.connect((x,0),(y,0));mix.append((x,y));A.extend((x,i) for i in (1,2));B.extend((y,i) for i in (1,2))
        rng.shuffle(A);rng.shuffle(B)
        for L in (A,B):
            for x,y in zip(L[:2*h:2],L[1:2*h:2]):q.connect(x,y)
        for x,y in zip(A[2*h:],B[2*h:]):q.connect(x,y)
        if len(components(q))==1:break
    v,(Q,O)=product(q,d);qm=dict(zip(sorted(q.agents),sorted(Q)));dm=dict(zip(sorted(d.agents),sorted(O)));D=sub(v,O);mix=[tuple(qm[x] for x in p) for p in mix]
    ws=collections.defaultdict(list)
    for e in wires(v):
        if all(x in Q for x,i in e) and cls(v,e[0])==cls(v,e[1]):ws[cls(v,e[0])].append(e)
    for es in ws.values():rng.shuffle(es)
    guards=[];release=[];bad=[]
    def add(w,e,sp,rel=False,defect=False):
        p=tuple(insert(v,w,e,'direct_'+sp)['ids']);guards.append(p)
        if rel:release.append(p)
        if defect:bad.append(p)
    for e in chosen:
        ee=tuple((dm[x],i) for x,i in e)
        if e in groups[0]:add(ws[0].pop(),ee,'delta',True)
        elif e in groups[1]:add(ws[1].pop(),ee,'gamma',True)
        else:add(ws[1].pop(),ee,'gamma',True,True)
    for _ in range(gooda-ca):add(ws[0].pop(),ws[0].pop(),'delta')
    for _ in range(goodg-cb):add(ws[1].pop(),ws[1].pop(),'gamma')
    for _ in range(k-cross):add(ws[1].pop(),ws[0].pop(),'gamma',False,True)
    assert len(components(v))==1 and set(mix+guards)<=set(v.active_pairs());assert len(mix+guards)==phi(d)+4*k
    return v,D,mix+guards,release,bad

def controls(d):
    rows=[];total=collections.Counter()
    for k in (0,1):
        for cuts in (2,3,4):
            for cross in range(k+1):
                for i in range(4):
                    seed=162000+1000*k+100*cuts+10*cross+i;rng=random.Random(seed);u,D,events,release,bad=build(d,k,cuts,cross,seed);O=set(D.agents);orders=[events,events[::-1],rng.sample(events,len(events))];trials=[];codes=[]
                    missing=[e for e in wires(D) if u.wires[e[0]]!=e[1]];assert len(missing)==cuts
                    for order in orders:
                        v=clone(u);gains=[];sep=None;peak=len(v.agents)
                        for j,p in enumerate(order,1):
                            h=potential3(v);v.rewrite(*p);gain=(potential3(v)-h)//3;assert gain==(-3 if p in bad else 1);gains.append(gain);peak=max(peak,len(v.agents))
                            if sep is None and O in components(v):sep=j
                        assert sep is not None and set(D.wires.items())==set(sub(v,O).wires.items());assert sum(gains)==phi(d)
                        rem=sub(v,set(v.agents)-O);assert len(components(rem))==1 and len(rem.agents)==len(u.agents);assert collections.Counter(rem.agents.values())==collections.Counter(u.agents.values());returned=mapping(u,rem) is not None;codes.append(canon(v));trials.append(dict(trace=order,final=v.state(),gains=gains,separation=sep,peak=peak,returned=returned));total.update(trials=1,events=len(order),returns=int(returned))
                    assert all(c==codes[0] for c in codes)
                    v=clone(D);tr=[]
                    for _ in range(128):
                        p=rng.choice(v.active_pairs());v.rewrite(*p);tr.append(p);assert 12<=len(v.agents)<=52
                    assert not O&set(v.agents);rows.append(dict(k=k,cuts=cuts,cross=cross,seed=seed,root=u.state(),donor=D.state(),missing=missing,trials=trials,continuation=tr,continuation_final=v.state()));total.update(roots=1,continuation_steps=len(tr))
    return dict(totals=dict(total),rows=rows)

def protected_search(root,D,cap=100,preferred=()):
    O=set(D.agents);budgets=[ledger(D,k) for k in (0,1)];M,G,A,_=budgets[-1];target=canon(root);stats=collections.Counter();seen=set();hits=[];examples=[]
    def colored(v):
        def code(a):
            k,order=rooted(v,a);return tuple((r,x if x in O else 0) for x,r in zip(order,k))
        return tuple(sorted(code(min(g&O)) if g&O else min(code(a) for a in g) for g in components(v)))
    def dfs(v,m,g,a,k,tr,p):
        if stats['states']>=cap:stats['capped_branches']+=1;return
        missing=[e for e in wires(D) if v.wires[e[0]]!=e[1]]
        if any(v.wires[x][0] in O or v.wires[x][1]==0 for e in missing for x in e):stats['locked_or_wrong_internal']+=1;return
        cross=sum(cls(D,x)!=cls(D,y) for x,y in missing)
        if cross>1-k or len(missing)>2*(G-g+A-a):stats['closure_bound']+=1;return
        key=(m,g,a,k,colored(v))
        if key in seen:stats['memo_hits']+=1;return
        seen.add(key);stats['states']+=1
        if (m,g,a,k) in budgets:
            L=len(tr);stats[f'ledger_{L}']+=1
            if not missing:
                assert O in components(v);stats[f'closed_{L}']+=1;rem=sub(v,set(v.agents)-O)
                if len(examples)<2:examples.append(dict(trace=tr,final=v.state(),ledger=L))
                if canon(rem)==target:hits.append(dict(trace=tr,final=v.state(),mapping=mapping(root,rem)));stats['hits']+=1
            if L==phi(D)+4:return
        pairs=v.active_pairs()
        if len(tr)<len(preferred):
            prefer=tuple(preferred[len(tr)]);pairs=sorted(pairs,key=lambda p:p!=prefer)
        for pair in pairs:
            if O.intersection(pair):continue
            x,y=[v.agents[i] for i in pair];nm=m+int(x!=y);ng=g+int(x==y=='gamma');na=a+int(x==y=='delta')
            if nm>M or ng>G or na>A:continue
            w=clone(v);w.rewrite(*pair);stats['native_trials']+=1;np=phi(w);gain=np-p;assert gain in (1,-3,-7);nk=k+(1-gain)//4
            if nk>1:stats['defect_rejected']+=1;continue
            new=sum(w.wires[x]==y for x,y in missing);stats['closed_wires']+=new;stats['closure_events']+=bool(new)
            dfs(w,nm,ng,na,nk,tr+[pair],np)
    dfs(root,0,0,0,0,[],phi(root));return dict(stats=dict(stats),complete=not stats['capped_branches'],hits=hits,examples=examples)

def search(d):
    rng=random.Random(162888);rows=[];tot=collections.Counter();es=wires(d);same=[e for e in es if cls(d,e[0])==cls(d,e[1])];cross=[e for e in es if e not in same]
    for n in (4,6,8,12):
        count=0
        while count<12:
            q=random_root(rng,n);marks=[e for e in wires(q) if all(i!=0 for x,i in e)]
            if len(components(q))!=1 or len(marks)<4:continue
            count+=1
            for k in (2,3,4):
                for c in (0,1):
                    e=rng.sample(same,k-c)+rng.sample(cross,c);w=rng.sample(marks,k);f=[rng.randrange(2) for _ in e];u,_,O,D=graft_many(q,d,w,e,f)
                    if len(components(u))!=1:tot['disconnected_roots']+=1;continue
                    z=protected_search(u,D);tot.update(z['stats']);tot.update(cases=1,complete=int(z['complete']));rows.append(dict(n=n,cuts=k,cross=c,root=u.state(),donor=D.state(),**z))
    return dict(totals=dict(tot),rows=rows,cap=100,seed=162888)

if __name__=='__main__':
    d=clone(load('g162_phase.json')['witness']['state']);z=controls(d);save('g162_controls.json',z);print('controls',z['totals'],flush=True);z=search(d);save('g162_multicut.json',z);print('search',z['totals'],flush=True)
