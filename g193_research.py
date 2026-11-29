"""G-193: admissible species-ledger and inventory-aware split synthesis."""
from g192_research import *
from g192_audit import species, RULE_VECTORS
from functools import lru_cache
REQ=((1,1,0),(2,0,0),(0,2,0),(0,0,2),(1,0,1),(0,1,1))
SPLIT={1,2,4,5}
INF=10**9

@lru_cache(None)
def relaxed_reverse(target,depth,inventory):
    """Reverse count-only BFS, tracking whether a possible splitting rule occurs."""
    start=(target,False);d={start:0};q=deque([start])
    while q:
        x,f=q.popleft();n=d[(x,f)]
        if n==depth:continue
        for i,v in enumerate(RULE_VECTORS):
            y=tuple(a-b for a,b in zip(x,v))
            if inventory and any(a<b for a,b in zip(y,REQ[i])):continue
            k=(y,f or i in SPLIT)
            if k not in d:d[k]=n+1;q.append(k)
    return d

def bound(a,b,mode,limit,split=False):
    if mode=='population':return (abs(sum(a)-sum(b))+1)//2
    # Translation invariance permits one shared table for unrestricted vectors.
    if mode=='ledger':x=tuple(i-j for i,j in zip(a,b));t=relaxed_reverse((0,0,0),limit,False)
    elif mode=='inventory':x=a;t=relaxed_reverse(b,limit,True)
    else:raise ValueError(mode)
    return t.get((x,True),INF) if split else min(t.get((x,False),INF),t.get((x,True),INF))

def add(a,b):return tuple(x+y for x,y in zip(a,b))

def bank_from(base,rows):
    b=dict(base)
    for r in rows:
        k=canon(ready(r['initial']));x=(r['initial'],r['trace'])
        if k not in b or len(x[1])<len(b[k][1]):b[k]=x
    return b

def branch(X,T,bank,budget,mode,cap,stats):
    target=canon(T);ts=species(T);k=canon(X);lb=bound(species(X),ts,mode,budget)
    if lb>budget:stats['branch_root_prune']+=1;return None
    row=bank.get(k);known=row if row is not None and len(row[1])<=budget else None
    if known is not None and len(known[1])==lb:stats['bank_optimal']+=1;return known
    horizon=min(budget,len(known[1])-1) if known else budget
    q=deque([(X.state(),[],k)]);seen={k};omitted=False;stats['branch_queries']+=1
    while q:
        s,t,k=q.popleft();u=Universe.from_state(s)
        if k==target:
            if omitted:stats['branch_capped']+=1
            return (X.state(),t)
        if len(t)>=horizon:continue
        for p in u.active_pairs():
            v=Universe.from_state(s);v.rewrite(*p);stats['branch_trials']+=1
            if bound(species(v),ts,mode,horizon-len(t)-1)>horizon-len(t)-1:stats['branch_prune']+=1;continue
            key=canon(v)
            if key in seen:continue
            if len(seen)>=cap:omitted=True;stats['branch_omitted']+=1;continue
            seen.add(key);q.append((v.state(),t+[list(p)],key))
    if omitted:stats['branch_capped']+=1
    if known:stats['bank_fallback']+=1
    return known

def search(root,P,pb,Ds,dbanks,depth,cap,mode,branchcap=48):
    root=ready(root.state());pk=canon(P);ps=species(P);ds=[species(d) for d in Ds];total=[add(ps,d) for d in ds];stats=Counter();cache={};memo={};key=canon(root);best={key:0};q=[(0,0,root.state(),[],key)];serial=0
    def lookup(X,T,b,budget):
        k=(canon(X),canon(T),budget)
        if k not in memo:memo[k]=branch(X,T,b,budget,mode,branchcap,stats)
        return memo[k]
    def result(hit=None):
        return dict(mode=mode,depth=depth,cap=cap,branchcap=branchcap,states=len(best),stats=dict(stats),status='hit' if hit else ('capped' if stats['omitted'] or stats['branch_capped'] else 'restricted_negative'),hit=hit)
    while q:
        cost,_,s,t,key=heappop(q)
        if best[key]!=cost:continue
        u=Universe.from_state(s);stats['expanded']+=1
        if cost>=depth:continue
        if all(bound(species(u),x,mode,depth-cost,True)>depth-cost for x in total):stats['trunk_root_prune']+=1;continue
        for pair in u.active_pairs():
            v=Universe.from_state(s);v.rewrite(*pair);tt=t+[list(pair)];stats['native_trials']+=1;cs=components(v)
            if len(cs)==2:
                stats['split_checks']+=1;budget=min(6,depth-len(tt))
                for i,j in ((0,1),(1,0)):
                    A,B=component(v,cs[i]),component(v,cs[j]);a_lb=bound(species(A),ps,mode,budget)
                    for di,D in enumerate(Ds):
                        b_lb=bound(species(B),ds[di],mode,budget)
                        if a_lb+b_lb>budget:stats['split_prune']+=1;continue
                        a=lookup(A,P,pb,budget-b_lb)
                        if a is None:continue
                        b=lookup(B,D,dbanks[di],budget-len(a[1]))
                        if b is None:continue
                        w,tr,ls=apply_bank(v,[(cs[i],a),(cs[j],b)]);assert canon(w)==tuple(sorted(pk+canon(D)));assert len(tt+tr)<=depth
                        return result(dict(trace=tt+tr,final=w.state(),daughter=di,repair=ls))
            if len(cs)!=1:contract(v,tt,stats,cache)
            if len(components(v))!=1 or len(tt)>depth:continue
            c=len(tt)
            if all(bound(species(v),x,mode,depth-c,True)>depth-c for x in total):stats['trunk_prune']+=1;continue
            k=canon(v)
            if c>=best.get(k,INF):continue
            if k not in best and len(best)>=cap:stats['omitted']+=1;continue
            serial+=1;best[k]=c;heappush(q,(c,serial,v.state(),tt,k))
    return result()

def setup():
    z=read('g192_evidence.json');ws=read('g064_results.json')['witnesses'];Ds=[ready(w['initial']) for w in ws];dbanks=[]
    for w,rows in zip(ws,z['daughter_repairs']):
        b,_=phase_bank(w);dbanks.append(bank_from(b,rows))
    return z,Ds,dbanks

def run():
    z,Ds,dbanks=setup();rows=[];controls=[]
    indices=[0,1,4,6,10,12,13,14,15,16,17,18,19]
    for idx in indices:
        r=z['rows'][idx];P=ready(r['initial']);b,_=parent_bank(P);pb=bank_from(b,z['parent_repairs'][idx]);tiers=[]
        for depth,cap in ([(10,100),(14,240)] if idx in (0,12,15,17,18,19) else [(10,100)]):
            results=[search(P,P,pb,Ds,dbanks,depth,cap,m) for m in ('population','ledger','inventory')];tiers.append(results)
            print(r['label'],depth,[(x['mode'],x['status'],x['states'],x['stats'].get('native_trials',0),x['stats'].get('branch_trials',0)) for x in results],flush=True)
        rows.append(dict(label=r['label'],index=idx,initial=P.state(),tiers=tiers))
        open('g193_partial.tmp','w').write(json.dumps(rows,separators=(',',':')))
    for r in z['controls']:
        D=Ds[r['daughter']];root=ready(r['initial']);b=dbanks[r['daughter']];rr=[search(root,D,b,[D],[b],r['construction'],180,m,128) for m in ('population','ledger','inventory')]
        assert all(x['status']=='hit' for x in rr),(r['construction'],rr)
        controls.append(dict(initial=root.state(),daughter=r['daughter'],results=rr));print('control',r['daughter'],r['construction'],[len(x['hit']['trace']) for x in rr],flush=True)
    return dict(rows=rows,controls=controls,selection=indices,bank_sizes=list(map(len,dbanks)))
if __name__=='__main__':
    z=run();open('g193_evidence.json','w').write(json.dumps(z,separators=(',',':'))+'\n')
