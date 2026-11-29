"""G-190: finite native waste contraction and split-local target synthesis."""
from g189_research import *
from g189_waste import extinction
from g187_audit import lift
from collections import deque
from heapq import heappush,heappop

def ready(s):
    u=Universe.from_state(s);u.capacity=10000;u.fuel=1000000;return u

def contract(u,t,stats,cache):
    for ids in components(u):
        z=component(u,ids);k=canon(z)
        if k not in cache:
            tt=extinction(z,8)
            if tt is None:continue
            cache[k]=(z.state(),tt)
        ref,tt=cache[k];_,out=lift(u,ref,ids,tt,t);assert not out
        stats['contractions']+=1;stats['erasure_steps']+=len(tt)

def trunk(state,cache,steps=80,popcap=192):
    u=ready(state);initial=u.state();t=[];stats=collections.Counter();hist={};status='step_cap';cycle=None;peak=len(u.agents)
    while True:
        cs=components(u)
        if len(cs)!=1:status='extinct' if not cs else 'unresolved_split';break
        if len(u.agents)<=80:
            k=canon(u)
            if k in hist:
                oldstep,oldids=hist[k];cycle=dict(start=oldstep,end=len(t),turnover=not bool(oldids&set(u.agents)));status='cycle';break
            hist[k]=(len(t),set(u.agents))
        ps=u.active_pairs()
        if not ps:status='normal';break
        if len(t)+len(ps)>steps:break
        if len(u.agents)+2*len(ps)>popcap:status='population_cap';break
        for p in ps:u.rewrite(*p);t.append(list(p));peak=max(peak,len(u.agents))
        stats['rounds']+=1;contract(u,t,stats,cache)
        if len(t)>=steps:break
    return dict(initial=initial,final=u.state(),trace=t,status=status,cycle=cycle,peak=peak,stats=dict(stats))

def exact_branch(B,T,depth,cap=64):
    target=canon(T);q=deque([(B.state(),[])]);seen={canon(B)};stats=collections.Counter()
    while q:
        s,t=q.popleft();u=Universe.from_state(s)
        if canon(u)==target:return dict(trace=t,final=s,complete=True,stats=dict(stats),states=len(seen))
        if len(t)==depth:continue
        for p in u.active_pairs():
            v=Universe.from_state(s);v.rewrite(*p);stats['trials']+=1
            if abs(len(v.agents)-len(T.agents))>2*(depth-len(t)-1):continue
            k=canon(v)
            if k in seen:continue
            if len(seen)>=cap:stats['omitted']+=1;continue
            seen.add(k);q.append((v.state(),t+[list(p)]))
    return dict(trace=None,complete=not stats['omitted'],stats=dict(stats),states=len(seen))

def factor(u,P,D,budget,memo,stats,branchcap=64):
    cs=components(u)
    if len(cs)!=2:return None
    solutions=[]
    for a,b in (cs,cs[::-1]):
        A,B=component(u,a),component(u,b)
        if abs(len(A.agents)-len(P.agents))+abs(len(B.agents)-len(D.agents))>2*budget:continue
        ans=[]
        for X,Y,ids in ((A,P,a),(B,D,b)):
            k=(canon(X),canon(Y),budget,branchcap)
            if k not in memo:
                memo[k]=(X.state(),exact_branch(X,Y,budget,branchcap));stats['branch_queries']+=1;stats['branch_trials']+=memo[k][1]['stats'].get('trials',0)
            ref,r=memo[k];stats['branch_lookups']+=1
            if r['trace'] is None:
                if not r['complete']:stats['branch_capped']+=1
                break
            ans.append((ref,r,ids))
        if len(ans)!=2 or sum(len(r['trace']) for _,r,_ in ans)>budget:continue
        v=Universe.from_state(u.state());t=[]
        for ref,r,ids in ans:lift(v,ref,ids,r['trace'],t)
        assert canon(v)==tuple(sorted(canon(P)+canon(D)));solutions.append(dict(trace=t,final=v.state(),branch_lengths=[len(r['trace']) for _,r,_ in ans]))
    return min(solutions,key=lambda r:len(r['trace'])) if solutions else None

def search(P,D,cache,depth=10,cap=80,repair=3):
    root=ready(P.state());q=[(0,0,root.state(),[])];best={canon(root):0};serial=0;stats=collections.Counter();memo={}
    while q:
        cost,_,s,t=heappop(q);u=Universe.from_state(s)
        if cost!=best[canon(u)]:continue
        stats['expanded']+=1
        if cost>=depth:continue
        for p in u.active_pairs():
            v=Universe.from_state(s);v.rewrite(*p);tt=t+[list(p)];stats['native_trials']+=1
            cs=components(v)
            if len(cs)==2:
                stats['split_checks']+=1;r=factor(v,P,D,min(repair,depth-len(tt)),memo,stats)
                if r is not None:return dict(initial=root.state(),depth=depth,cap=cap,repair=repair,states=len(best),stats=dict(stats),status='hit',hit=dict(trace=tt+r['trace'],split=len(tt),final=r['final'],branch_lengths=r['branch_lengths']))
            if len(cs)!=1:contract(v,tt,stats,cache)
            if len(components(v))!=1 or len(tt)>depth:continue
            c=len(tt)
            if len(v.agents)+2*(depth-c)<len(P.agents)+len(D.agents):continue
            k=canon(v)
            if c>=best.get(k,10**9):continue
            if k not in best and len(best)>=cap:stats['omitted']+=1;continue
            serial+=1;best[k]=c;heappush(q,(c,serial,v.state(),tt))
    status='capped' if stats['omitted'] or stats['branch_capped'] else 'restricted_negative'
    return dict(initial=root.state(),depth=depth,cap=cap,repair=repair,states=len(best),stats=dict(stats),status=status,hit=None)

def phase_controls():
    from g189_synthesis import bridge_targets
    rows=[]
    for w in read('g064_results.json')['witnesses']:
        D=ready(w['initial']);u=ready(w['initial']);u.rewrite(*w['pairs'][0]);A=ready(u.state())
        assert canon(A)!=canon(D)
        targets,_=bridge_targets(A,A);state,p=next(iter(targets.values()));v=ready(state);v.rewrite(*p);stats=collections.Counter();r=factor(v,D,D,6,{},stats,128);assert r
        rows.append(dict(initial=state,trace=[p]+r['trace'],final=r['final'],target=D.state(),branch_lengths=r['branch_lengths'],stats=dict(stats)))
    return rows

def run():
    z=read('g189_branches.json');cache={};rng=random.Random(190001);nodes=z['nodes'];rows=[];seen=set()
    pool=[i for i,n in enumerate(nodes) if n['status'] in ('node_cap','round_cap','population_cap') and len(n.get('final',n['initial'])['agents'])<=96];rng.shuffle(pool)
    for i in pool:
        n=nodes[i];state=n.get('final',n['initial']);u=ready(state);k=canon(u)
        if k in seen:continue
        seen.add(k);r=trunk(state,cache);r['index']=i;rows.append(r)
        if len(rows)>=24:break
    print('trunks',collections.Counter(r['status'] for r in rows),flush=True)
    old=read('g189_waste.json')['rows'];parents=[('inherited:'+str(r['index']),ready(r['initial'])) for r in old[:12]];seen={canon(p) for _,p in parents}
    for n in (8,10,12):
        count=0
        while count<3:
            p=random3(n,rng);k=canon(p)
            if len(components(p))!=1 or set(p.agents.values())!=set(ARITY) or not any({p.agents[a],p.agents[b]}=={'gamma','delta'} for a,b in p.active_pairs()) or k in seen:continue
            seen.add(k);parents.append((f'fresh:{n}:{count}',p));count+=1
    ds=[ready(w['initial']) for w in read('g064_results.json')['witnesses']];srows=[]
    for label,p in parents:
        for d,D in enumerate(ds):
            r=search(p,D,cache);r.update(label=label,daughter=d);srows.append(r)
        print(label,[(x['status'],x['states']) for x in srows[-2:]],flush=True)
    return dict(seed=190001,extinction_types=len(cache),trunks=rows,searches=srows,daughters=[x.state() for x in ds],controls=phase_controls(),extinction_certificates=list(cache.values()))
if __name__=='__main__':
    z=run();open('g190_evidence.json','w').write(json.dumps(z,separators=(',',':'))+'\n')
