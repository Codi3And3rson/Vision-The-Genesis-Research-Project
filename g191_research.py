"""G-191: complete closed connected one-event inversion and phase-aware split search.
Inverse operations construct offline candidates only. Every certificate uses native rewrites.
"""
from g190_research import *
from g190_audit import join
from g164_research import inverse_ann
from itertools import combinations,product

SPEC=('gamma','delta')
def edges(u):return [(a,b) for a,b in sorted(u.wires.items()) if a<b]
def closed(u):return len(u.wires)==sum(ARITY[s]+1 for s in u.agents.values())
def cut(u,e):
    a,b=e;assert u.wires.pop(a)==b and u.wires.pop(b)==a

def inverse_erase(u,a,b,sp):
    v=ready(u.state());x,y=v.wires[a,0],v.wires[b,0]
    cut(v,((a,0),x))
    if x!=(b,0):cut(v,((b,0),y))
    del v.agents[a];del v.agents[b]
    c,d=v.new_agent(sp),v.new_agent('epsilon');v.connect((c,0),(d,0))
    if x==(b,0):v.connect((c,1),(c,2))
    else:v.connect((c,1),x);v.connect((c,2),y)
    return v,(c,d)

def inverse_internal(u,e,sp,positions,flip):
    v=ready(u.state());cut(v,e);a,b=v.new_agent(sp),v.new_agent(sp);v.connect((a,0),(b,0));ports=[(a,1),(a,2),(b,1),(b,2)]
    z=e[::-1] if flip else e
    for i,p in zip(positions,z):v.connect(ports[i],p)
    rest=[p for i,p in enumerate(ports) if i not in positions];v.connect(*rest)
    return v,(a,b)

def inverse_commute(u,p,q,r,s):
    old={p,q,r,s};v=ready(u.state());a,b=v.new_agent('gamma'),v.new_agent('delta');mp={(p,0):(a,1),(q,0):(a,2),(r,0):(b,1),(s,0):(b,2)}
    es=edges(v)
    for e in es:
        if any(x[0] in old for x in e):cut(v,e)
    for x in old:del v.agents[x]
    for x,y in es:
        if not any(z[0] in old for z in (x,y)):continue
        if (x[0] in old and x not in mp) or (y[0] in old and y not in mp):continue
        v.connect(mp.get(x,x),mp.get(y,y))
    v.connect((a,0),(b,0));return v,(a,b)

def invert(T,split=False):
    """All connected closed predecessors of nonempty connected T, or two-part T.
    For two components use only cross-component edge pairs or epsilon leaves.
    For one component include internal feedback annihilation and mixed blocks.
    """
    assert closed(T);cs=components(T);assert len(cs)==(2 if split else 1)
    out={};stats=collections.Counter();target=canon(T);es=edges(T);eps=[a for a,s in T.agents.items() if s=='epsilon'];owner={a:i for i,ids in enumerate(cs) for a in ids}
    def add(v,p,rule):
        stats['descriptions']+=1
        if len(components(v))!=1:return
        assert closed(v);w=ready(v.state());actual=w.rewrite(*p);assert actual==rule and canon(w)==target,(rule,actual)
        stats['native_verified']+=1;stats[rule]+=1;k=canon(v)
        if k not in out:out[k]=(v.state(),list(p),rule)
    for e,f in combinations(es,2):
        if split and owner[e[0][0]]==owner[f[0][0]]:continue
        for sp,x,y,swap in product(SPEC,(0,1),(0,1),(0,1)):
            ee=e[::-1] if x else e;ff=f[::-1] if y else f
            if swap:ee,ff=ff,ee
            v,p=inverse_ann(ready(T.state()),sp,ee,ff);add(v,p,sp+'-'+sp)
    for a,b in combinations(eps,2):
        if split and owner[a]==owner[b]:continue
        for sp,order in product(SPEC,(0,1)):
            v,p=inverse_erase(T,*( (a,b) if not order else (b,a)),sp);add(v,p,sp+'-epsilon')
    if not split:
        for e,sp,positions,flip in product(es,SPEC,list(combinations(range(4),2)),(0,1)):
            v,p=inverse_internal(T,e,sp,positions,flip)
            # Only connected predecessors. Closed internal configurations that
            # leave a two-endpoint wire are valid; validate by native replay.
            add(v,p,sp+'-'+sp)
        for p,sym in T.agents.items():
            if sym!='delta':continue
            r,rp=T.wires[p,1];s,sp=T.wires[p,2]
            if rp!=1 or sp!=1 or r==s or T.agents[r]!='gamma' or T.agents[s]!='gamma':continue
            q,qp=T.wires[r,2]
            if qp!=1 or q==p or T.agents[q]!='delta' or T.wires[q,2]!=(s,2):continue
            v,pair=inverse_commute(T,p,q,r,s);add(v,pair,'gamma-delta')
    stats['unique']=len(out);return out,dict(stats)

def phase_bank(w):
    u=ready(w['initial']);phases=[]
    for p in w['pairs']:
        phases.append(u.state());u.rewrite(*p)
    assert canon(u)==canon(ready(w['initial']))
    bank={};stats=collections.Counter()
    for i,s in enumerate(phases):
        v=ready(s);t=w['pairs'][i:];t=[] if i==0 else t
        k=canon(v);bank[k]=(s,t)
    for i,s in enumerate(phases):
        inv,st=invert(ready(s));stats.update(st)
        suffix=[] if i==0 else w['pairs'][i:]
        for k,(ref,p,rule) in inv.items():
            v=ready(ref);v.rewrite(*p);t=[p];ids=set(v.agents);lift(v,s,ids,suffix,t)
            assert canon(v)==canon(ready(w['initial']))
            if k not in bank or len(t)<len(bank[k][1]):bank[k]=(ref,t)
    # A connected predecessor containing epsilon cannot directly reduce to an
    # epsilon-free target. Permit a native split with a detached epsilon pair,
    # then its actual annihilation, and follow the certified phase suffix.
    W=Universe(capacity=10000,fuel=1000000);x=W.new_agent('epsilon');y=W.new_agent('epsilon');W.connect((x,0),(y,0))
    for i,s in enumerate(phases):
        A=ready(s);T=join(A,W);inv,st=invert(T,split=True);stats['waste_bridge_descriptions']+=st['native_verified'];stats['waste_bridge_unique']+=len(inv)
        suffix=[] if i==0 else w['pairs'][i:]
        for k,(ref,p,rule) in inv.items():
            v=ready(ref);v.rewrite(*p);cs=components(v);assert len(cs)==2
            ids=next(c for c in cs if mapping(A,component(v,c)));waste=next(c for c in cs if c!=ids);t=[p];pair=sorted(waste);assert v.rewrite(*pair)=='epsilon-epsilon';t.append(pair);lift(v,s,ids,suffix,t)
            assert canon(v)==canon(ready(w['initial']))
            if k not in bank or len(t)<len(bank[k][1]):bank[k]=(ref,t);stats['waste_repair_admitted']+=1
    return bank,dict(stats)

def parent_bank(P):
    inv,st=invert(P);bank={canon(P):(P.state(),[])}
    for k,(s,p,_) in inv.items():bank.setdefault(k,(s,[p]))
    return bank,st

def apply_bank(u,assign):
    v=Universe.from_state(u.state());trace=[];lengths=[]
    for ids,(ref,t) in assign:
        lengths.append(len(t));lift(v,ref,ids,t,trace)
    return v,trace,lengths

def search(P,dbanks,Ds,cache,depth=12,cap=140):
    pb,invstats=parent_bank(P);stats=collections.Counter();root=ready(P.state());rootkey=canon(root);q=[(0,0,root.state(),[])];best={rootkey:0};serial=0;hits=[]
    while q:
        cost,_,s,t=heappop(q);u=ready(s)
        if best[canon(u)]!=cost:continue
        stats['expanded']+=1
        if cost>=depth:continue
        for pair in u.active_pairs():
            v=ready(s);v.rewrite(*pair);tt=t+[list(pair)];stats['native_trials']+=1;cs=components(v)
            if len(cs)==2:
                stats['split_checks']+=1;keys=[canon(component(v,c)) for c in cs]
                for i,j in ((0,1),(1,0)):
                    a=pb.get(keys[i]);
                    if a is None:continue
                    stats['parent_bank_matches']+=1
                    for di,db in enumerate(dbanks):
                        b=db.get(keys[j]);
                        if b is None:continue
                        stats['paired_bank_matches']+=1
                        if len(tt)+len(a[1])+len(b[1])>depth:continue
                        w,tr,ls=apply_bank(v,[(cs[i],a),(cs[j],b)]);assert canon(w)==tuple(sorted(canon(P)+canon(Ds[di])))
                        hits.append(dict(daughter=di,trace=tt+tr,final=w.state(),split=len(tt),repair=ls));return dict(initial=root.state(),depth=depth,cap=cap,stats=dict(stats),inverse_stats=invstats,parent_bank=len(pb),states=len(best),status='hit',hits=hits)
            if len(cs)!=1:contract(v,tt,stats,cache)
            if len(components(v))!=1 or len(tt)>depth:continue
            c=len(tt);k=canon(v)
            if len(v.agents)+2*(depth-c)<len(P.agents)+min(len(D.agents) for D in Ds):continue
            if c>=best.get(k,10**9):continue
            if k not in best and len(best)>=cap:stats['omitted']+=1;continue
            serial+=1;best[k]=c;heappush(q,(c,serial,v.state(),tt))
    return dict(initial=root.state(),depth=depth,cap=cap,stats=dict(stats),inverse_stats=invstats,parent_bank=len(pb),states=len(best),status='capped' if stats['omitted'] else 'restricted_negative',hits=hits)

def audit():
    # Exhaustive within inherited six-agent family + complete four-agent binary mixed family.
    from g064_recurrence import worlds
    _,six=roots6();seen=set();four=[]
    for u in worlds(4,False):
        k=canon(u)
        if k not in seen:seen.add(k);four.append(ready(u.state()))
    # Additional complete four-agent same-symbol active-pair family. This
    # deliberately includes annihilation splits omitted by the mixed-root family.
    extra=[]
    for sp in SPEC:
        for tail in product(ARITY,repeat=2):
            kinds=(sp,sp)+tail
            ports=[(a,p) for a,s in enumerate(kinds,1) for p in range(ARITY[s]+1) if (a,p) not in ((1,0),(2,0))]
            for es in matchings(ports,False):
                u=Universe(capacity=10000,fuel=1000000)
                for s in kinds:u.new_agent(s)
                u.connect((1,0),(2,0))
                for a,b in es:u.connect(a,b)
                if len(components(u))!=1:continue
                k=canon(u)
                if k not in seen:seen.add(k);extra.append(u)
    cache={};stats=collections.Counter();examples={}
    for u in four+six+extra:
        stats['roots']+=1
        for p in u.active_pairs():
            v=ready(u.state());rule=v.rewrite(*p);stats['forward_trials']+=1
            cs=components(v)
            if len(cs) not in (1,2):continue
            if len(cs)==1 and (len(v.agents)>8 or stats['connected:'+rule]>=24):continue # stratified connected sample
            k=canon(v)
            if k not in cache:
                bank,st=invert(v,split=len(cs)==2);cache[k]=set(bank);stats['inverse_targets']+=1;stats['inverse_native_verified']+=st['native_verified']
            assert canon(u) in cache[k],(rule,u.state(),v.state());stats['recovered']+=1;stats['split_recovered' if len(cs)==2 else 'connected_recovered']+=1
            if len(cs)==2:
                stats['split:'+rule]+=1;examples.setdefault(rule,dict(initial=u.state(),pair=list(p),final=v.state()))
            else:stats['connected:'+rule]+=1
    return dict(stats=dict(stats),examples=examples)

def run():
    ws=read('g064_results.json')['witnesses'];Ds=[ready(w['initial']) for w in ws];banks=[];bst=[]
    for w in ws:
        b,s=phase_bank(w);banks.append(b);bst.append(dict(size=len(b),**s))
    print('daughter banks',bst,flush=True)
    # New selection: candidates with many active branches and split events, then
    # previously capped G190 parents. Selection is heuristic, not nonsterility proof.
    old=read('g190_evidence.json');screen=read('g188_screen.json');pool=[(i,r) for i,r in enumerate(screen['rows']) if r['status'] in ('round_cap','population_cap')];pool.sort(key=lambda z:(-z[1]['max_active'],-z[1]['splits'],z[1]['peak'],z[0]));parents=[];seen=set()
    for i,r in pool:
        p=ready(r['initial']);k=canon(p)
        if k in seen:continue
        seen.add(k);parents.append(('rank:'+str(i),p))
        if len(parents)==12:break
    for r in old['searches']:
        if r['status']!='capped':continue
        p=ready(r['initial']);k=canon(p)
        if k in seen:continue
        seen.add(k);parents.append(('g190:'+r['label'],p))
    for r in old['searches']:
        if r['status']!='restricted_negative':continue
        p=ready(r['initial']);k=canon(p)
        if k in seen:continue
        seen.add(k);parents.append(('g190-negative:'+r['label'],p))
        if len(parents)>=27:break
    cache={};rows=[]
    for label,p in parents:
        r=search(p,banks,Ds,cache);r['label']=label;rows.append(r);print(label,r['status'],r['states'],r['stats'],flush=True)
    # Independent split controls including erasure-based bridges with native repair.
    controls=[]
    for di,w in enumerate(ws):
        # Use a parent phase and a daughter phase that contain epsilon leaves only
        # if available via inverse repair. Select erasure inverse of root as repair.
        D=Ds[di];db=banks[di];cands=[(s,t) for s,t in db.values() if len(t)>0]
        for desired in ('gamma-gamma','delta-delta','gamma-epsilon','delta-epsilon'):
            mode='erase' if desired.endswith('-epsilon') else 'ann'
            found=False
            for a,at in cands:
                A=ready(a)
                if mode=='erase' and 'epsilon' not in A.agents.values():continue
                B=A;T=join(A,B);bridge,st=invert(T,split=True)
                for s,p,rule in bridge.values():
                    if rule!=desired:continue
                    v=ready(s);v.rewrite(*p);cs=components(v);assert len(cs)==2
                    w2,t,ls=apply_bank(v,[(ids,db[canon(component(v,ids))]) for ids in cs]);assert canon(w2)==tuple(sorted(canon(D)+canon(D)))
                    controls.append(dict(daughter=di,mode=mode,rule=rule,initial=s,trace=[p]+t,final=w2.state(),repair=ls,bridge_stats=st));found=True;break
                if found:break
            assert found,(di,desired)
    return dict(daughter_banks=bst,rows=rows,controls=controls,extinction_certificates=list(cache.values()))
if __name__=='__main__':
    import sys
    if 'audit' in sys.argv:
        z=audit();name='g191_inverse_audit.json';print(z['stats'],flush=True)
    else:z=run();name='g191_evidence.json'
    open(name,'w').write(json.dumps(z,separators=(',',':'))+'\n')
