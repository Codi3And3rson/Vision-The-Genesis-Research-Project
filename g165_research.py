"""Exact topology/ledger frontier search, defect-filtered local inverses."""
from g164_inverse import *
from g164_search import stitch
RULES=('gamma-delta','gamma-gamma','delta-delta')
def defect(u,v):
    g=phi(v)-phi(u);assert g in (1,-3,-7);return (1-g)//4

def filtered(u,quota,K,stats):
    ws=wires(u)
    if quota[0]:
        for b in sorted(blocks(u)):
            stats['descriptions_admitted']+=1;yield 0,0,*inverse_mixed(u,b)
    for i,sp in enumerate(('gamma','delta'),1):
        if not quota[i]:continue
        c=int(sp=='delta');good={e:all(cls(u,p)==1-c for p in e) for e in ws}
        if K>=2:
            for v,p in inverse_ann_small(u,sp):stats['descriptions_admitted']+=1;yield i,2,v,p
        else:stats['descriptions_filtered']+=3
        for e in ws:
            k=1 if good[e] else 2
            if k>K:stats['descriptions_filtered']+=12;continue
            for v,p in inverse_ann_small(u,sp,e):stats['descriptions_admitted']+=1;yield i,k,v,p
        for e,f in itertools.permutations(ws,2):
            k=2-int(good[e])-int(good[f])
            if k>K:stats['descriptions_filtered']+=4;continue
            for a,b in itertools.product((False,True),repeat=2):
                stats['descriptions_admitted']+=1;yield i,k,*inverse_ann(u,sp,e[::-1] if a else e,f[::-1] if b else f)

def ledger_trace(u,trace):
    v=clone(u);q=[0]*3;k=0
    for p in trace:
        old=clone(v);q[RULES.index(v.rewrite(*p))]+=1;k+=defect(old,v)
    return v,tuple(q),k

def inc(q,i):return tuple(x+int(j==i) for j,x in enumerate(q))
def key(u,q,k):return (q,k,canon(u))
def front(root,q,K,depth,reverse=False,cap=10000):
    stats=collections.Counter();zero=(0,0,0);root=clone(root);F={key(root,zero,0):(root,[])};layers=[1];complete=True
    for dep in range(depth):
        N={};stop=False
        for (used,k,_),(u,log) in F.items():
            stats['expanded']+=1;left=tuple(a-b for a,b in zip(q,used))
            if reverse:
                def opts():
                    for i,j,v,p in filtered(u,left,K-k,stats):
                        w=clone(v);assert w.rewrite(*p)==RULES[i];assert defect(v,w)==j
                        assert (w.agents==u.agents and w.wires==u.wires) if i else canon(w)==canon(u)
                        stats['native_checks']+=1;yield i,j,v,(v.state(),p,u.state())
            else:
                def opts():
                    for p in u.active_pairs():
                        a,b=[u.agents[x] for x in p];i=0 if a!=b else 1 if a=='gamma' else 2
                        if not left[i]:continue
                        v=clone(u);assert v.rewrite(*p)==RULES[i];j=defect(u,v);stats['native_checks']+=1
                        if j>K-k:stats['defect_rejected']+=1;continue
                        yield i,j,v,tuple(p)
            for i,j,v,entry in opts():
                nq=inc(used,i);nk=k+j
                if K-nk>2*(q[1]+q[2]-nq[1]-nq[2]):stats['defect_infeasible']+=1;continue
                a=key(v,nq,nk)
                if a in N:stats['memo_hits']+=1;continue
                if len(N)>=cap:stop=True;complete=False;break
                N[a]=(v,log+[entry]);stats['admitted']+=1
            if stop:break
        F=N;layers.append(len(F))
        if stop or not F:break
    return F,dict(stats),layers,complete

def meet(P,T,q,K,split,fcap=10000,bcap=10000):
    L=sum(q);F,fs,fl,fc=front(P,q,K,split,cap=fcap);B,bs,bl,bc=front(T,q,K,L-split,True,bcap)
    hits=[];matches=0
    if len(fl)==split+1 and len(bl)==L-split+1:
        for (c,k,t),(v,log) in F.items():
            other=(tuple(a-b for a,b in zip(q,c)),K-k,t)
            if other not in B:continue
            matches+=1
            if not hits:
                w,tail=stitch(v,B[other][1]);assert canon(w)==canon(T)
                replay,counts,defects=ledger_trace(P,log+tail);assert canon(replay)==canon(T) and counts==q and defects==K
                hits.append(dict(trace=log+tail,final=replay.state()))
    return dict(quota=q,K=K,split=split,forward=fs,backward=bs,forward_layers=fl,backward_layers=bl,forward_complete=fc,backward_complete=bc,complete=fc and bc,matches=matches,witnesses=hits)

def diamonds():
    rng=random.Random(165001);stats=collections.Counter()
    roots=[random_root(rng,n) for n in (2,4,6,8,10,12) for _ in range(50)]
    states,_=phase_states();roots.extend(map(clone,states))
    for u in roots:
        stats['roots']+=1
        for p,r in itertools.combinations(u.active_pairs(),2):
            assert not set(p)&set(r);a=clone(u);b=clone(u)
            a.rewrite(*p);assert r in a.active_pairs();a.rewrite(*r)
            b.rewrite(*r);assert p in b.active_pairs();b.rewrite(*p)
            assert canon(a)==canon(b);stats['diamonds']+=1
    return dict(stats)

def filter_audit():
    rng=random.Random(165002);stats=collections.Counter()
    for u in [Universe(capacity=10000,fuel=1000000)]+[random_root(rng,n) for n in (2,4,6) for _ in range(3)]:
        expected=[set() for _ in range(3)];counts=[0]*3
        for rule,v,p in predecessor_family(u):
            w=clone(v);assert w.rewrite(*p)==rule;assert canon(w)==canon(u);k=defect(v,w);a=(RULES.index(rule),k,canon(v));stats['unfiltered']+=1
            for K in range(k,3):expected[K].add(a);counts[K]+=1
        for K in range(3):
            s=collections.Counter();got=set();n=0
            for i,k,v,p in filtered(u,(1,1,1),K,s):
                w=clone(v);assert w.rewrite(*p)==RULES[i] and defect(v,w)==k and canon(w)==canon(u);got.add((i,k,canon(v)));n+=1
            assert got==expected[K] and n==counts[K];assert n+s['descriptions_filtered']==len(blocks(u))+8*len(wires(u))**2+16*len(wires(u))+6
            stats['filtered_replays']+=n;stats['comparisons']+=1
    return dict(stats)
def run():
    rows=[];states,tr=phase_states();controls=load('g164_controls.json')['rows'];mixed=load('g163_controls.json')['rows']
    def add(label,P,T,q,K,split,fcap=10000,bcap=10000):
        r=meet(P,T,q,K,split,fcap,bcap);r.update(label=label,root=P.state(),target=T.state(),fcap=fcap,bcap=bcap);rows.append(r);print(label,{k:r[k] for k in ('complete','matches','forward_layers','backward_layers')},flush=True)
        save('g165_results.json',dict(rows=rows))
    for a,b in ((9,13),(21,25),(26,30),(41,45),(42,46)):
        P=clone(states[a]);T,q,K=ledger_trace(P,tr[a:b]);add(f'phase_{a}_{b}',P,T,q,K,3)
    rng=random.Random(165003)
    for n in (2,4,6):
        for j in range(4):
            P=random_root(rng,n);v=clone(P);trace=[]
            for _ in range(2):
                if not v.active_pairs():break
                p=rng.choice(v.active_pairs());v.rewrite(*p);trace.append(p)
            if len(trace)!=2:continue
            T,q,K=ledger_trace(P,trace);add(f'small_{n}_{j}',P,T,q,K,1)
            for _ in range(100):
                if not len(T.agents):break
                U=random_root(rng,len(T.agents))
                if collections.Counter(U.agents.values())==collections.Counter(T.agents.values()) and phi(U)==phi(T) and canon(U)!=canon(T):
                    add(f'small_alternate_{n}_{j}',P,U,q,K,1);break
    for group,rs in [('active', [controls[0],controls[4]]),('mixed_age',[r for r in mixed if r['new_daughter']>0][:2])]:
        for i,r in enumerate(rs):
            u=clone(r['root']);trace=r['trace']
            for p in trace[:-3]:u.rewrite(*p)
            T,q,K=ledger_trace(u,trace[-3:]);assert T.state()==r['final'];add(f'{group}_suffix_{i}',u,T,q,K,2)
    for i in (0,4):
        r=controls[i];P=clone(r['root']);D=sub(clone(r['final']),set(r['daughter_ids']));T,_=product(P,D);q=ledger(D,0)[:3];add(f'exact_product_{i}',P,T,q,0,sum(q)-1,fcap=500,bcap=50000)
    z=dict(rows=rows,diamond=diamonds(),filter_audit=filter_audit());save('g165_results.json',z);print(z['diamond'],z['filter_audit'],flush=True)
if __name__=='__main__':run()
