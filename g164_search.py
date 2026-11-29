"""Bounded two-sided search against exact indexed parent-plus-daughter target."""
from g164_research import *

def backward(P,D,K,depth=3,width=6,samples=12,seed=164):
    target,_=product(P,D);quota=ledger(D,K)[:3];rng=random.Random(seed);stats=collections.Counter();front=[(target.state(),(0,0,0),0,[])];seen=set();layers=[]
    for dep in range(depth):
        pool=[]
        for state,c,k,log in front:
            u=clone(state);pot=phi(u);stats['expanded']+=1;ws=wires(u);opts=[];comps=components(u)
            if c[0]<quota[0]:opts.extend((0,*inverse_mixed(u,b)) for b in sorted(blocks(u)))
            for i,sp in [(1,'gamma'),(2,'delta')]:
                if c[i]>=quota[i] or len(ws)<2:continue
                by=[[e for e in ws if e[0][0] in g] for g in sorted(comps,key=lambda g:min(g))]
                for t in range(samples):
                    if len(by)>1 and t%2==0:
                        a,b=rng.sample(by,2);e,f=rng.choice(a),rng.choice(b)
                    else:e,f=rng.sample(ws,2)
                    e=e[::-1] if rng.randrange(2) else e;f=f[::-1] if rng.randrange(2) else f;opts.append((i,*inverse_ann(u,sp,e,f)))
            for i,v,pair in opts:
                stats['inverse_trials']+=1;gain=pot-phi(v);assert gain in (1,-3,-7);nk=k+(1-gain)//4
                check=clone(v);check.rewrite(*pair)
                if i:assert check.agents==u.agents and check.wires==u.wires
                else:assert canon(check)==canon(u)
                stats['native_inverse_checks']+=1;stats['bridging_candidates']+=int(len(components(v))<len(comps))
                if nk>K:stats['defect_rejected']+=1;continue
                cc=list(c);cc[i]+=1;cc=tuple(cc);key=(cc,nk,canon(v))
                if key in seen:stats['memo_hits']+=1;continue
                seen.add(key);stats['admitted']+=1
                score=(abs(len(components(v))-1),abs(len(blocks(v))-len(blocks(P))),abs(len(v.agents)-len(P.agents)),abs(inactive(v)-inactive(P)))
                pool.append((score,v.state(),cc,nk,log+[(v.state(),pair,u.state())]))
        pool.sort(key=lambda x:x[0]);stats['beam_discarded']+=max(0,len(pool)-width);front=[(s,c,k,l) for _,s,c,k,l in pool[:width]];layers.append(len(front))
    return front,dict(stats),layers

def multi_mapping(a,b):
    rem=list(components(b));out={}
    for g in components(a):
        x=sub(a,g)
        for j,h in enumerate(rem):
            m=mapping(x,sub(b,h))
            if m:out.update(m);rem.pop(j);break
        else:raise AssertionError('different topology')
    assert not rem and verify_mapping(a,b,out);return out

def stitch(v,log):
    v=clone(v);trace=[]
    for before,pair,after in reversed(log):
        m=multi_mapping(clone(before),v);q=tuple(m[a] for a in pair);v.rewrite(*q);trace.append(q);assert canon(v)==canon(clone(after))
    return v,trace

def forward(P,D,K,back,depth=3,width=8):
    quota=ledger(D,K)[:3];L=sum(quota);goal,_=product(P,D);target=canon(goal);bp=len(blocks(P))+len(blocks(D));stats=collections.Counter();front=[(P.state(),(0,0,0),0,[])];seen=set();backkeys={(tuple(q-c for q,c in zip(quota,cc)),K-k,canon(clone(s))):log for s,cc,k,log in back};hits=[];meet=[];max_depth=0;old=set(P.agents)
    for dep in range(L):
        pool=[]
        for state,c,k,log in front:
            u=clone(state);pot=phi(u);B=blocks(u);stats['expanded']+=1
            for pair in u.active_pairs():
                a,b=[u.agents[x] for x in pair];i=0 if a!=b else 1 if a=='gamma' else 2
                if c[i]>=quota[i]:continue
                v=clone(u);v.rewrite(*pair);stats['native_trials']+=1;nk=k+(1-(phi(v)-pot))//4
                if nk>K:stats['defect_rejected']+=1;continue
                cc=list(c);cc[i]+=1;cc=tuple(cc);bs=blocks(v);bm=len(bs);remaining=L-dep-1
                stats['motif_destroying_trials']+=bool(B-bs);stats['newborn_consuming_trials']+=bool(set(pair)-old)
                if bm+quota[0]-cc[0]-2*remaining+(K-nk+1)//2>bp:stats['motif_pruned']+=1;continue
                key=(cc,nk,canon(v))
                if key in seen:stats['memo_hits']+=1;continue
                seen.add(key);stats['admitted']+=1;trace=log+[pair];max_depth=max(max_depth,dep+1)
                if dep+1==L-depth and key in backkeys:
                    f,suffix=stitch(v,backkeys[key]);assert canon(f)==target;meet.append(dict(trace=trace+suffix,final=f.state()));stats['meetings']+=1
                if dep+1==L:
                    assert cc==quota and nk==K;stats['ledger_endpoints']+=1
                    if key[2]==target:hits.append(dict(trace=trace,final=v.state()));stats['returns']+=1
                    continue
                ba={a for b in bs for a in b};recycle=sum(bool(set(p)&ba) for p in v.active_pairs());score=(max(0,bm-bp),-recycle,abs(len(v.agents)-len(goal.agents)),abs(len(components(v))-2))
                pool.append((score,v.state(),cc,nk,trace))
        if not pool:break
        pool.sort(key=lambda x:x[0]);stats['beam_discarded']+=max(0,len(pool)-width);front=[(s,c,k,l) for _,s,c,k,l in pool[:width]]
    return dict(stats=dict(stats),hits=hits,meetings=meet,max_depth=max_depth)

def run(indices=(0,4,8,12,16),budgets=(0,1,2)):
    z=load('g164_controls.json');rows=[]
    for i in indices:
        r=z['rows'][i];P=clone(r['root']);v=clone(r['final']);D=sub(v,set(r['daughter_ids']))
        for K in budgets:
            b,s,l=backward(P,D,K,seed=164000+i*10+K);f=forward(P,D,K,b);rows.append(dict(index=i,K=K,backward=s,layers=l,forward=f));print('search',i,K,s,f['stats'],'depth',f['max_depth'],flush=True);save('g164_search.json',dict(rows=rows))
if __name__=='__main__':run()
