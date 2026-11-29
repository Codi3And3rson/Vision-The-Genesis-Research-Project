"""G-194: inventory-indexed split frontiers and cross-grafted recurrent phases.
All grafting and inversion occur offline; accepted traces use unchanged native rewrites.
"""
from g193_research import *
from g188_research import scan

RULE={'gamma-gamma':1,'delta-delta':2,'gamma-delta':0}

def phase_roots():
    ws=read('g064_results.json')['witnesses'];out=[]
    for i,w in enumerate(ws):
        u=ready(w['initial']);out.append((i,0,u.state()));u.rewrite(*w['pairs'][0]);out.append((i,1,u.state()))
    return out

def grafts():
    phases=phase_roots();seen=set();out=[];stats=Counter()
    for i,(_,_,a) in enumerate(phases):
        for j in range(i,len(phases)):
            A,B=ready(a),ready(phases[j][2]);T=join(A,B);cs=components(T);assert len(cs)==2
            aa,bb=cs;ea=[e for e in edges(T) if e[0][0] in aa];eb=[e for e in edges(T) if e[0][0] in bb]
            for x,y,flip in product(ea,eb,(0,1)):
                stats['labelled']+=1;u=ready(T.state());cut(u,x);cut(u,y);z=y[::-1] if flip else y
                u.connect(x[0],z[0]);u.connect(x[1],z[1]);assert closed(u)
                if len(components(u))!=1:continue
                stats['connected']+=1
                if not any({u.agents[p],u.agents[q]}=={'gamma','delta'} for p,q in u.active_pairs()):continue
                stats['mixed_active']+=1;k=canon(u)
                if k in seen:continue
                seen.add(k);out.append(dict(initial=u.state(),phases=[i,j],graft=[x,y,flip]))
    return out,dict(stats)

def forward(root,target,depth,cap):
    """Connected-prefix BFS; all reachable prefixes within the cap and ledger bound."""
    root=ready(root.state());key=canon(root);best={key:(root.state(),[])};q=deque([key]);stats=Counter();counts=collections.defaultdict(list)
    while q:
        k=q.popleft();s,t=best[k];u=Universe.from_state(s);counts[species(u)].append(k);stats['expanded']+=1
        if len(t)>=depth-1:continue
        if bound(species(u),target,'inventory',depth-len(t),True)>depth-len(t):stats['root_prune']+=1;continue
        for pair in u.active_pairs():
            v=Universe.from_state(s);v.rewrite(*pair);stats['native_trials']+=1
            if len(components(v))!=1:stats['split_skips']+=1;continue
            n=len(t)+1
            if bound(species(v),target,'inventory',depth-n,True)>depth-n:stats['ledger_prune']+=1;continue
            k2=canon(v)
            if k2 in best:continue
            if len(best)>=cap:stats['omitted']+=1;continue
            best[k2]=(v.state(),t+[list(pair)]);q.append(k2)
    return best,counts,dict(stats)

def mixed_inverse(T):
    for p,sym in T.agents.items():
        if sym!='delta':continue
        r,rp=T.wires[p,1];s,sp=T.wires[p,2]
        if rp!=1 or sp!=1 or r==s or T.agents[r]!='gamma' or T.agents[s]!='gamma':continue
        q,qp=T.wires[r,2]
        if qp!=1 or q==p or T.agents[q]!='delta' or T.wires[q,2]!=(s,2):continue
        yield inverse_commute(T,p,q,r,s)

def frontiers(T,best,counts,budget):
    """Complete exact one-step ann splits and two-step mixed->ann suffixes,
    conditional on actual forward inventory buckets; epsilon-free closed targets only.
    No claim of exhaustiveness for other suffix patterns or capped prefixes.
    """
    assert len(components(T))==2 and species(T)[2]==0;stats=Counter();tk=canon(T);tc=species(T);front={};hits=[]
    def allowed(c,n):return any(len(best[k][1])+n<=budget for k in counts.get(c,()))
    def match(u,t):
        k=canon(u);n=len(t);old=front.get(k)
        if old is None or n<old:front[k]=n
        if k not in best or len(best[k][1])+n>budget:return
        s,prefix=best[k];v=Universe.from_state(s);tr=list(prefix);lift(v,u.state(),set(v.agents),t,tr);assert canon(v)==tk
        hits.append(dict(initial=None,trace=tr,final=v.state(),prefix=len(prefix),suffix=n));stats['matches']+=1
    cs=components(T);a,b=cs;ea=[e for e in edges(T) if e[0][0] in a];eb=[e for e in edges(T) if e[0][0] in b]
    seen=set()
    for sp in ('gamma','delta'):
        pc=tuple(x-y for x,y in zip(tc,RULE_VECTORS[RULE[sp+'-'+sp]]));mc=tuple(x-y for x,y in zip(pc,RULE_VECTORS[0]));one=allowed(pc,1);two=allowed(mc,2)
        possible=len(ea)*len(eb)*8;stats['possible_descriptions']+=possible
        if not (one or two):stats['inventory_skipped_descriptions']+=possible;continue
        for e,f,x,y,swap in product(ea,eb,(0,1),(0,1),(0,1)):
            ee=e[::-1] if x else e;ff=f[::-1] if y else f
            if swap:ee,ff=ff,ee
            Q,p=inverse_ann(ready(T.state()),sp,ee,ff);assert len(components(Q))==1 and species(Q)==pc
            w=ready(Q.state());assert w.rewrite(*p)==sp+'-'+sp and canon(w)==tk;stats['verified_split_descriptions']+=1
            k=canon(Q)
            if k in seen:continue
            seen.add(k);stats['unique_split_bridges']+=1
            if one:match(Q,[list(p)])
            if not two:continue
            for R,r in mixed_inverse(Q):
                if len(components(R))!=1:continue
                assert species(R)==mc;v=ready(R.state());assert v.rewrite(*r)=='gamma-delta' and canon(v)==k
                t=[list(r)];lift(v,Q.state(),set(v.agents),[list(p)],t);assert canon(v)==tk;stats['verified_mixed_predecessors']+=1;match(R,t)
    return dict(stats=dict(stats),frontier_size=len(front),hits=hits)

def search(root,P,D,depth=10,cap=160):
    T=join(P,D);best,counts,st=forward(root,species(T),depth,cap);r=frontiers(T,best,counts,depth)
    for h in r['hits']:h['initial']=ready(root.state()).state()
    return dict(initial=ready(root.state()).state(),target=T.state(),budget=depth,cap=cap,states=len(best),buckets=len(counts),forward=st,**r,status='hit' if r['hits'] else 'capped' if st.get('omitted') else 'restricted_negative')

def controls():
    ps=phase_roots();rows=[]
    for i in (1,3):
        P=ready(ps[i][2]);D=ready(ps[2-i//2*2][2]) # other family phase zero
        T=join(P,D);inv,_=invert(T,split=True);chosen=None
        for s,p,rule in inv.values():
            Q=ready(s)
            for R,r in mixed_inverse(Q):
                if len(components(R))!=1 or canon(R) in inv:continue
                chosen=(R,Q);break
            if chosen:break
        assert chosen;R,Q=chosen
        for root,budget in ((Q,1),(R,2)):
            z=search(root,P,D,budget,40);assert z['status']=='hit';assert any(h['suffix']==budget and h['prefix']==0 for h in z['hits']);rows.append(z)
    return rows

def run():
    raw,gs=grafts();old={canon(ready(r['initial'])) for r in read('g192_evidence.json')['rows']};old.update(canon(ready(r['initial'])) for r in read('g188_screen.json')['rows']);rows=[]
    for r in raw:
        P=ready(r['initial']);z=scan(P,rounds=8,popcap=64);z.update(phases=r['phases'],graft=r['graft'],new_vs_screen=canon(P) not in old);rows.append(z)
    print('grafts',gs,len(rows),Counter(r['status'] for r in rows),flush=True)
    pool=[(i,r) for i,r in enumerate(rows) if r['status'] in ('round_cap','population_cap') and r['new_vs_screen']];pool.sort(key=lambda z:(-z[1]['max_active'],-z[1]['splits'],z[1]['peak'],z[0]));selected=[];signatures=set()
    for i,r in pool:
        sig=(tuple(r['phases']),r['max_active'],r['splits'],r['peak'])
        if sig in signatures:continue
        signatures.add(sig);selected.append(i)
        if len(selected)==8:break
    D=ready(phase_roots()[0][2]);searches=[]
    for i in selected:
        P=ready(rows[i]['initial']);z=search(P,P,D,10,160);z['index']=i;searches.append(z);print('search',i,z['status'],z['states'],z['stats'],flush=True)
    c=controls();print('controls',len(c),[len(x['hits']) for x in c],flush=True)
    return dict(graft_stats=gs,screen=rows,searches=searches,controls=c,selected=selected)
if __name__=='__main__':
    z=run();open('g194_evidence.json','w').write(json.dumps(z,separators=(',',':'))+'\n')
