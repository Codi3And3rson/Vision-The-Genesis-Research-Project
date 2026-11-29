"""Endpoint-conditioned inverse synthesis, using unchanged native rules."""
from g177_research import *
from g165_research import front, defect, RULES
from g164_inverse import inverse_ann_small

def distance(u,t):
    s=signatures(u)
    return tuple(sum(v for k,v in z.items() if k[0]==kind) for kind in ('edge','star') for z in (t-s,s-t))
def bounds(d,left):
    m,g,a=left;h=g+a;L=m+h
    return all(x<=y for x,y in zip(d,(5*L,8*m+2*h,6*L,8*m+4*h)))
def options(u,left,K,rng,samples):
    if left[0]:
        for b in sorted(blocks(u)):yield 0,0,*inverse_mixed(u,b)
    ws=wires(u);cs=components(u);by={a:j for j,g in enumerate(cs) for a in g}
    for i,sp in enumerate(('gamma','delta'),1):
        if not left[i]:continue
        c=int(sp=='delta');good=[e for e in ws if all(cls(u,p)==1-c for p in e)];bad=[e for e in ws if e not in good]
        ks=[k for k in range(min(2,K)+1) if (len(good)>=2 if k==0 else bool(good and bad) if k==1 else len(bad)>=2)]
        for j in range(samples):
            if not ks:break
            k=rng.choice(ks);group=good if k==0 else bad
            if k==1:e,f=rng.choice(good),rng.choice(bad)
            else:e,f=rng.sample(group,2)
            if len(cs)>1 and j%2==0:
                bridge=[z for z in group if by[z[0][0]]!=by[e[0][0]]]
                if bridge:f=rng.choice(bridge)
            if rng.randrange(2):e=e[::-1]
            if rng.randrange(2):f=f[::-1]
            yield i,k,*inverse_ann(u,sp,e,f)
        if K>=1 and good:yield i,1,*rng.choice(list(inverse_ann_small(u,sp,rng.choice(good))))
        if K>=2:
            if bad:yield i,2,*rng.choice(list(inverse_ann_small(u,sp,rng.choice(bad))))
            yield i,2,*rng.choice(list(inverse_ann_small(u,sp)))
def fixed(P,T,q,K,seed,width=4,samples=8,split=2,policy='guided'):
    rng=random.Random(seed);L=sum(q);split=min(split,L);t=signatures(P);stats=collections.Counter()
    F,fs,fl,fc=front(P,q,K,split,cap=4000);assert fc
    target=canon(T);beam=[(T,(0,0,0),0,[])];layers=[1];best=None;hits=[]
    for step in range(L-split):
        pool=[];seen=set()
        for u,used,k,log in beam:
            left=tuple(a-b for a,b in zip(q,used));stats['expanded']+=1
            if policy=='motif':
                from g178_motifs import motif_options
                opts=motif_options(u,left,K-k,rng,samples,stats)
            else:opts=options(u,left,K-k,rng,samples)
            for i,j,v,p in opts:
                w=clone(v);assert w.rewrite(*p)==RULES[i] and defect(v,w)==j
                assert (w.agents==u.agents and w.wires==u.wires) if i else canon(w)==canon(u)
                stats['native_inverse_checks']+=1
                used2=tuple(a+int(i==h) for h,a in enumerate(used));k2=k+j;rem=tuple(a-b for a,b in zip(q,used2))
                if K-k2>2*(rem[1]+rem[2]):stats['defect_prunes']+=1;continue
                d=distance(v,t)
                if not bounds(d,rem):stats['inventory_prunes']+=1;continue
                if len(components(v))-1>rem[1]+rem[2]:stats['component_prunes']+=1;continue
                code=canon(v);key=(used2,k2,code)
                if key in seen:stats['duplicates']+=1;continue
                seen.add(key);stats['admitted']+=1;log2=log+[(v.state(),p,u.state())]
                if step+1==L-split:
                    stats['meeting_candidates']+=1
                    if best is None or sum(d)<best['distance']:best=dict(distance=sum(d),inventory=list(d),state=v.state(),used=used2,defect=k2,inverse_log=log2)
                    f=F.get((rem,K-k2,code))
                    if f:
                        a,pre=f;end,tail=stitch(a,log2);assert canon(end)==target
                        final,cost,defects=ledger_trace(P,pre+tail);assert cost==q and defects==K and canon(final)==target
                        hits.append(dict(trace=pre+tail,final=final.state()));stats['meetings']+=1
                    continue
                score=(sum(d),abs(len(components(v))-1),abs(len(v.agents)-len(P.agents)),rng.random()) if policy=='guided' else (rng.random(),)
                if policy=='motif':score=(max(0,rem[0]-len(blocks(v))-2*(rem[1]+rem[2])), -len(blocks(v)),sum(d),rng.random())
                pool.append((score,v,used2,k2,log2))
        if step+1==L-split:layers.append(stats['meeting_candidates']);break
        pool.sort(key=lambda x:x[0]);stats['beam_discarded']+=max(0,len(pool)-width);beam=[(u,c,k,l) for _,u,c,k,l in pool[:width]];layers.append(len(beam))
        if not beam:break
    return dict(policy=policy,seed=seed,width=width,samples=samples,split=split,forward_layers=fl,forward_stats=fs,forward_complete=fc,backward_layers=layers,stats=dict(stats),closest=best,witnesses=hits,complete=False)
def bound_audit():
    rng=random.Random(178111);stats=collections.Counter();rows=[]
    states,tr=phase_states();roots=[clone(s) for s in states[::4]]
    for n in (2,4,6,8,10,12):roots.extend(random_root(rng,n) for _ in range(20))
    for u in roots:
        for p in u.active_pairs():
            v=clone(u);rule=v.rewrite(*p);i=RULES.index(rule);q=tuple(int(i==j) for j in range(3));d=distance(v,signatures(u));assert bounds(d,q),(rule,d)
            stats[rule]+=1
            if i:stats['ann_exterior_'+str(sum(u.wires[a,j][0] not in p for a in p for j in (1,2)))]+=1
            stats['native_steps']+=1
    for a,b in ((0,4),(9,13),(21,25),(26,30),(41,45),(42,46)):
        P=clone(states[a]);T,q,k=ledger_trace(P,tr[a:b]);assert canon(T)==canon(clone(states[b]));d=distance(T,signatures(P));assert bounds(d,q)
        F,fs,fl,fc=front(P,q,k,b-a-1,cap=10000);B,bs,bl,bc=front(T,q,k,1,True,cap=20000);assert fc and bc
        matched=[]
        for (used,j,code),(v,pre) in F.items():
            rem=tuple(x-y for x,y in zip(q,used));x=B.get((rem,k-j,code))
            if x:
                w,tail=stitch(v,x[1]);end,c,cost=ledger_trace(P,pre+tail);assert c==q and cost==k and canon(end)==canon(T)
                matched.append(dict(trace=pre+tail,final=end.state()))
        assert matched
        rows.append(dict(window=[a,b],q=q,K=k,distance=d,forward=fs,backward=bs,forward_layers=fl,backward_layers=bl,meetings=len(matched),witness=matched[0]))
    return dict(stats=dict(stats),controls=rows)
def run():
    states,_=phase_states();D=clone(states[31]);fresh=[];rng=random.Random(178777)
    for n in (8,12,16,20):
        for _ in range(10000):
            root=random_root(rng,n);root.capacity=10000
            if len(components(root))!=1:continue
            u=clone(root);trace=[]
            for _ in range(3):
                ps=[p for p in u.active_pairs() if u.agents[p[0]]!=u.agents[p[1]]]
                if not ps:break
                p=rng.choice(ps);u.rewrite(*p);trace.append(p)
            if len(trace)==3 and len(components(u))==1:break
        else:raise RuntimeError('root generation exhausted')
        fresh.append((u,dict(seed_root=root.state(),seed_trace=trace)))
    old=load('g177_results.json')['rows'];cases=[('inherited:'+str(i),clone(old[i]['root']),old[i]['K'],{}) for i in (0,3,6,9)]
    cases.extend(('fresh:'+str(i),P,i%2,meta) for i,(P,meta) in enumerate(fresh))
    rows=[]
    for i,(label,P,K,meta) in enumerate(cases):
        T,_=product(P,D);q=daughter_ledger(D,K)[:3];assert quota(P,T,K)==q
        row=dict(label=label,root=P.state(),target=T.state(),q=q,K=K,**meta);row['policies']={}
        for policy in ('guided','random'):
            z=fixed(P,T,q,K,178000+i,policy=policy);row['policies'][policy]=z
            print(label,policy,z['backward_layers'],z['stats'],flush=True)
        row['endpoint']=Constraints(P,T,K).solve(P,T,K,2000)
        rows.append(row);save('g178_results.json',dict(rows=rows));print('endpoint',label,row['endpoint']['complete'],bool(row['endpoint']['witness']),flush=True)
    save('g178_audit.json',bound_audit())
if __name__=='__main__':run()
