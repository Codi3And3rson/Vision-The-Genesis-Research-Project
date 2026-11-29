"""Age-aware native construction and bounded restoration, standard library."""
from g162_neighborhood import *

def blocks(u):
    out=set()
    for p,sp in u.agents.items():
        if sp!='delta':continue
        r,i=u.wires.get((p,1),(-1,-1));s,j=u.wires.get((p,2),(-1,-1))
        if i!=1 or j!=1 or r==s or u.agents.get(r)!='gamma' or u.agents.get(s)!='gamma':continue
        q,k=u.wires.get((r,2),(-1,-1))
        if k==1 and q!=p and u.agents.get(q)=='delta' and u.wires.get((q,2))==(s,2):out.add((p,q,r,s))
    assert len({a for b in out for a in b})==4*len(out)
    return out

def block_agents(u):return {a for b in blocks(u) for a in b}

def observe(root,trace):
    u=clone(root);O=set(u.agents);born=set();groups=[];used=set();rules=collections.Counter();gains=[];hist=[]
    for p in trace:
        full=block_agents(u);protected=set(p)<=full;before=potential3(u);n=u.next_id;rule=u.rewrite(*p);rules[rule]+=1;gain=(potential3(u)-before)//3;gains.append(gain);assert not protected or gain==1;fresh=set(range(n,u.next_id));born.update(fresh);used.update(p)
        if fresh:groups.append(fresh)
        assert len(fresh) in (0,4)
        S=O&set(u.agents);C=len(used&born);B=blocks(u);intact=[g for g in groups if g<=set(u.agents)]
        assert all(tuple(sorted(g)) in {tuple(sorted(b)) for b in B} for g in intact)
        assert len(B)>=len(groups)-C and inactive(u)<=2*len(S)+2*C
        assert len(S)==len(O)-2*sum(rules.values())+C
        hist.append([len(u.agents),inactive(u),len(B),len(S),C])
    return u,dict(rules=dict(rules),gains=gains,history=hist,old_survivors=len(O&set(u.agents)),newborn_consumed=len(used&born),intact_births=sum(g<=set(u.agents) for g in groups))

def phase_data():
    c=load('g162_phase.json')['certificate'];return clone(c['phase']),c['trace'][c['phase_end']:]

def attach(u,D,events,scaf,rng):
    mx={a for p in events if u.agents[p[0]]!=u.agents[p[1]] for a in p}
    def cross(v,e):return all(i for a,i in e) and cls(v,e[0])!=cls(v,e[1])
    ws=[e for e in wires(u) if cross(u,e) and all(a in mx for a,i in e)];es=[e for e in wires(scaf) if cross(scaf,e)];k=inactive(u)//2
    if min(len(ws),len(es))<k:return None
    for _ in range(40):
        marks=rng.sample(ws,k);edges=rng.sample(es,k);flips=[cls(u,w[0])!=cls(scaf,e[0]) for w,e in zip(marks,edges)]
        v,qm,S,_=graft_many(u,scaf,marks,edges,flips)
        if len(components(v))!=1:continue
        dm={a:qm[a] for a in D.agents};ds=Universe(capacity=10000,fuel=1000000);ds.agents={dm[a]:sp for a,sp in D.agents.items()};ds.next_id=v.next_id
        for (a,i),(b,j) in wires(D):ds.connect((dm[a],i),(dm[b],j))
        v.capacity=10000;v.fuel=1000000
        return v,ds,[tuple(qm[a] for a in p) for p in events],S,k
    return None

def construction(seed,k,pre):
    rng=random.Random(seed);d,tr=phase_data();prefix=tr[:pre];t=clone(d);used=set()
    for p in prefix:used.update(p);t.rewrite(*p)
    for j in range(250):
        u,D,events,_,_=build(d,k,2,k,seed*1000+j);dm=dict(zip(sorted(d.agents),sorted(D.agents)))
        missing=[e for e in wires(d) if u.wires[(dm[e[0][0]],e[0][1])]!=(dm[e[1][0]],e[1][1])]
        if any(a in used for e in missing for a,i in e):continue
        res=attach(u,D,events,d,rng)
        if res is None:continue
        u,D,events,S,cuts=res;break
    else:raise RuntimeError('no root')
    ids=dict(zip(sorted(d.agents),sorted(D.agents)));v=clone(u);trace=[];reference=clone(d)
    for p in prefix:
        q=tuple(ids[a] for a in p);assert tuple(sorted(q)) in v.active_pairs();n=v.next_id;rn=reference.next_id
        v.rewrite(*q);reference.rewrite(*p);trace.append(q)
        for a in p:del ids[a]
        for a,b in zip(range(rn,reference.next_id),range(n,v.next_id)):ids[a]=b
        assert len(components(v))==1
    for p in events:v.rewrite(*p);trace.append(p)
    F=set(ids.values());assert F in components(v);daughter=sub(v,F);assert verify_mapping(t,daughter,ids);R=sub(v,set(v.agents)-F)
    if len(components(R))!=1:return None
    final,obs=observe(u,trace);assert final.state()==v.state() and S<=set(R.agents)
    m,g,a,K=ledger(t,k);assert obs['rules']=={'gamma-delta':m,'gamma-gamma':g,'delta-delta':a};assert sum(obs['gains'])==phi(t)
    assert len(R.agents)==len(u.agents) and collections.Counter(R.agents.values())==collections.Counter(u.agents.values());assert potential3(R)==potential3(u)
    assert inactive(R)==inactive(u)
    bP,bD,bR=map(lambda x:len(blocks(x)),(u,daughter,R));returning=mapping(u,R)
    w=clone(daughter);cont=[]
    for _ in range(128):
        p=rng.choice(w.active_pairs());w.rewrite(*p);cont.append(p);assert 12<=len(w.agents)<=52
    assert not F&set(w.agents)
    return dict(seed=seed,k=k,prefix=pre,scaffold=sorted(S),scaffold_cuts=cuts,root=u.state(),trace=trace,final=v.state(),daughter_ids=sorted(F),daughter_reference=t.state(),daughter_mapping=ids,old_daughter=len(F&set(u.agents)),new_daughter=len(F-set(u.agents)),observed=obs,parent_inactive=inactive(u),remainder_inactive=inactive(R),parent_blocks=bP,daughter_blocks=bD,remainder_blocks=bR,required_newborn=max(0,m-bP-bD),returning=returning,continuation=cont,continuation_final=w.state())

def repair(row,width=12,maxK=4):
    P=clone(row['root']);v=clone(row['final']);R=sub(v,set(v.agents)-set(row['daughter_ids']));target=canon(P);sig=signature(P);ip=inactive(P);bp=len(blocks(P));stats=collections.Counter();examples=[];results=[]
    for K in range(1,maxK+1):
        L=4*K;quota=(2*K,K,K)
        if len(blocks(R))-bp>6*K-(K+1)//2:stats['motif_excluded_budgets']+=1;continue
        frontier=[(R.state(),[],(0,0,0),0)];seen=set();best=None
        for dep in range(L):
            pool=[]
            for state,tr,counts,k in frontier:
                u=clone(state);stats['expanded']+=1;p=phi(u);full=block_agents(u)
                for pair in u.active_pairs():
                    a,b=[u.agents[x] for x in pair];i=0 if a!=b else 1 if a=='gamma' else 2;c=list(counts);c[i]+=1;c=tuple(c)
                    if any(x>y for x,y in zip(c,quota)):continue
                    w=clone(u);w.rewrite(*pair);stats['native_trials']+=1;nk=k+(1-(phi(w)-p))//4
                    assert not set(pair)<=full or nk==k
                    if nk>K:stats['defect_rejected']+=1;continue
                    bm=len(blocks(w));remaining=L-dep-1
                    if bm+quota[0]-c[0]-2*remaining+(K-nk+1)//2>bp:stats['motif_pruned']+=1;continue
                    key=(c,nk,canon(w))
                    if key in seen:stats['memo_hits']+=1;continue
                    seen.add(key);stats['admitted']+=1
                    dist=sum(abs(a-b) for a,b in zip(sig,signature(w)));score=(dist+2*abs(inactive(w)-ip)+2*abs(bm-bp),dist,abs(inactive(w)-ip),abs(bm-bp));log=tr+[pair]
                    if dep+1==L:
                        assert c==quota and nk==K and phi(w)==phi(P);stats['ledger_endpoints']+=1;exact=key[2]==target;stats['returns']+=int(exact)
                        if best is None or score<best[0] or exact:best=(score,dict(trace=log,final=w.state(),score=score,returning=exact,K=K))
                    else:pool.append((score,w.state(),log,c,nk))
            if dep+1==L or not pool:break
            pool.sort(key=lambda x:x[0]);stats['beam_discarded']+=max(0,len(pool)-width);frontier=[(s,t,c,k) for _,s,t,c,k in pool[:width]]
        if best:examples.append(best[1])
        results.append(dict(K=K,best=best[0] if best else None))
    return dict(stats=dict(stats),examples=examples,budgets=results,width=width,maxK=maxK)

if __name__=='__main__':
    rows=[];tot=collections.Counter()
    for k in (0,1):
        for pre in (0,1,2):
            for i in range(4):
                r=construction(163000+k*100+pre*10+i,k,pre)
                if r is None:continue
                rows.append(r);tot.update(roots=1,events=len(r['trace']),continuation_steps=len(r['continuation']),mixed_age=int(r['new_daughter']>0),newborn_consuming=int(r['observed']['newborn_consumed']>0),inactive_restored=int(r['parent_inactive']==r['remainder_inactive']),returns=int(bool(r['returning'])))
    print('construction',dict(tot),flush=True);save('g163_controls.json',dict(totals=dict(tot),rows=rows))
    repairs=[];s=collections.Counter()
    for i,r in enumerate(rows):
        if i%4:continue
        z=repair(r);repairs.append(dict(index=i,**z));s.update(z['stats']);print('repair',i,z['stats'],flush=True)
    save('g163_repair.json',dict(totals=dict(s),rows=repairs));print('repair totals',dict(s),flush=True)
