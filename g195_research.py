"""G-195: conditioned double grafts, persistent capacity and depth-three suffixes.
All construction of candidates is offline; every claimed path uses native rewrites.
"""
from g194_audit import *
import random

def classify_screen(r):
    u=Universe.from_state(r['final']);cs=components(u)
    if r['status']!='cycle' or len(cs)!=2:return None
    certs=[lineage_cert(component(u,c).state()) for c in cs]
    if not all(certs):return None
    tr=[];v=Universe.from_state(u.state());old=set(v.agents)
    for ids,c in zip(cs,certs):
        _,new=lift(v,c['initial'],ids,c['trace'],tr);assert mapping(component(u,ids),component(v,new))
    assert canon(v)==canon(u) and not old&set(v.agents)
    return dict(certs=certs,trace=tr,final=v.state())

def split_profile(r):
    u=Universe.from_state(r['initial']);first=None;events=[]
    for i,p in enumerate(r['trace'],1):
        old=len(components(u));rule=u.rewrite(*p);cs=components(u)
        if len(cs)>old:
            e=dict(step=i,rule=rule,sizes=sorted(map(len,cs)),species=sorted(species(component(u,c)) for c in cs));events.append(e)
            if first is None:first=e
    assert u.state()==r['final'];return dict(first=first,events=events)

def double_grafts(z,a,limit=320):
    phases=phase_roots();rng=random.Random(195001);seen={canon(ready(r['initial'])) for r in z['screen']};out=[];attempts=0
    sources=[x['index'] for x in a['lineages']];rng.shuffle(sources)
    # Round-robin sample from all successful source architectures. Second swap
    # uses two still-present edges, one inside each ORIGINAL phase's agent set.
    for rep in range(8):
        for i in sources:
            r=z['screen'][i];A,B=[ready(phases[j][2]) for j in r['phases']];T=join(A,B);aa,bb=components(T)
            U=ready(r['initial']);ea=[e for e in edges(U) if all(p[0] in aa for p in e)];eb=[e for e in edges(U) if all(p[0] in bb for p in e)]
            if not ea or not eb:continue
            options=list(product(ea,eb,(0,1)));rng.shuffle(options)
            for x,y,f in options:
                attempts+=1;v=ready(U.state());cut(v,x);cut(v,y);yy=y[::-1] if f else y;v.connect(x[0],yy[0]);v.connect(x[1],yy[1]);assert closed(v)
                if len(components(v))!=1 or not any({v.agents[p],v.agents[q]}=={'gamma','delta'} for p,q in v.active_pairs()):continue
                k=canon(v)
                if k in seen:continue
                seen.add(k);out.append(dict(source=i,graft=[x,y,f],initial=v.state()));break
            if len(out)==limit:return out,attempts
    return out,attempts

def suffix3(T,best,counts,budget):
    """Inventory-filtered M^j A suffix j=0,1,2, binary closed targets."""
    tk=canon(T);tc=species(T);stats=Counter();hits=[];front={};cs=components(T);ea=[e for e in edges(T) if e[0][0] in cs[0]];eb=[e for e in edges(T) if e[0][0] in cs[1]]
    def allowed(c,n):return any(len(best[k][1])+n<=budget for k in counts.get(c,()))
    def match(u,t):
        n=len(t);k=canon(u);key=(k,n)
        if key in front:return
        front[key]=1;stats['frontier_'+str(n)]+=1
        if k not in best or len(best[k][1])+n>budget:return
        s,p=best[k];v=Universe.from_state(s);tr=list(p);lift(v,u.state(),set(v.agents),t,tr);assert canon(v)==tk
        hits.append(dict(initial=None,trace=tr,final=v.state(),prefix=len(p),suffix=n));stats['hits_'+str(n)]+=1
    for sp in ('gamma','delta'):
        pc=tuple(x-y for x,y in zip(tc,RULE_VECTORS[RULE[sp+'-'+sp]]));vs=[tuple(x-j*y for x,y in zip(pc,RULE_VECTORS[0])) for j in range(3)];ok=[allowed(c,j+1) for j,c in enumerate(vs)];seen=set();seen2=set()
        stats['possible']+=len(ea)*len(eb)*8
        if not any(ok):stats['inventory_skipped']+=len(ea)*len(eb)*8;continue
        for e,f,x,y,swap in product(ea,eb,(0,1),(0,1),(0,1)):
            ee=e[::-1] if x else e;ff=f[::-1] if y else f
            if swap:ee,ff=ff,ee
            Q,p=inverse_ann(ready(T.state()),sp,ee,ff);assert len(components(Q))==1;w=ready(Q.state());assert w.rewrite(*p)==sp+'-'+sp and canon(w)==tk;stats['split_verified']+=1;k=canon(Q)
            if k in seen:continue
            seen.add(k)
            if ok[0]:match(Q,[list(p)])
            if not any(ok[1:]):continue
            for R,r in mixed_inverse(Q):
                if len(components(R))!=1:continue
                v=ready(R.state());assert v.rewrite(*r)=='gamma-delta' and canon(v)==k;t=[list(r)];lift(v,Q.state(),set(v.agents),[list(p)],t);assert canon(v)==tk;stats['mixed_verified']+=1
                if ok[1]:match(R,t)
                if not ok[2]:continue
                kr=canon(R)
                if kr in seen2:continue
                seen2.add(kr)
                for S,s in mixed_inverse(R):
                    if len(components(S))!=1:continue
                    w=ready(S.state());assert w.rewrite(*s)=='gamma-delta' and canon(w)==kr;tt=[list(s)];lift(w,R.state(),set(w.agents),t,tt);assert canon(w)==tk;stats['second_mixed_verified']+=1;match(S,tt)
    return dict(stats=dict(stats),hits=hits)

def search3(root,T,budget,cap):
    best,counts,fs=forward(root,species(T),budget,cap);r=suffix3(T,best,counts,budget)
    for h in r['hits']:h['initial']=ready(root.state()).state()
    return dict(initial=ready(root.state()).state(),target=T.state(),budget=budget,cap=cap,states=len(best),forward=fs,**r,status='hit' if r['hits'] else 'capped' if fs.get('omitted') else 'restricted_negative')

def suffix_audit(z):
    T=ready(z['target']);tk=canon(T);best,_,fs=forward(ready(z['initial']),species(T),z['budget'],z['cap']);assert fs==z['forward'];expected=set();stats=Counter()
    for k,(s,t) in best.items():
        def walk(state,n):
            if len(t)+n>=z['budget'] or n==3:return
            u=Universe.from_state(state)
            for p in u.active_pairs():
                v=Universe.from_state(state);rule=v.rewrite(*p);stats['trials_'+str(n+1)]+=1
                if rule in ('gamma-gamma','delta-delta') and canon(v)==tk:expected.add((k,n+1))
                if rule=='gamma-delta' and len(components(v))==1:walk(v.state(),n+1)
        walk(s,0)
    actual=set()
    for h in z['hits']:
        u=Universe.from_state(h['initial']);k=canon(u)
        for i,p in enumerate(h['trace']):
            if i==h['prefix']:k=canon(u)
            u.rewrite(*p)
        assert u.state()==h['final'] and canon(u)==tk;actual.add((k,h['suffix']))
    assert expected==actual,(len(expected),len(actual));return dict(states=len(best),matches=len(actual),**stats)

def controls3():
    # Find an actual M,M,A precursor by inverse reconstruction from a known target.
    rows=[]
    for c in controls()[::2]:
        T=ready(c['target']);inv,_=invert(T,split=True);found=None
        for qs,p,_ in inv.values():
            Q=ready(qs)
            for R,r in mixed_inverse(Q):
                for S,s in mixed_inverse(R):
                    if len(components(S))==1:found=S;break
                if found:break
            if found:break
        if found:
            z=search3(found,T,3,50);assert any(h['prefix']==0 and h['suffix']==3 for h in z['hits']);rows.append(z)
    return rows

def run_screen():
    z=read('g194_evidence.json');a=read('g194_audit.json');profiles=[dict(index=x['index'],**split_profile(z['screen'][x['index']])) for x in a['lineages']];print('profiles',len(profiles),Counter(p['first']['rule'] for p in profiles),flush=True)
    extended=[]
    for i,r in enumerate(z['screen']):
        if r['status']!='population_cap':continue
        s=scan(ready(r['initial']),rounds=16,popcap=128);s['index']=i;s['lineage']=classify_screen(s);extended.append(s)
    print('extended',len(extended),Counter(r['status'] for r in extended),flush=True)
    raw,attempts=double_grafts(z,a);rows=[]
    for r in raw:
        s=scan(ready(r['initial']),rounds=12,popcap=96);s.update(source=r['source'],graft=r['graft'],lineage=classify_screen(s));rows.append(s)
    print('double',len(rows),attempts,Counter(r['status'] for r in rows),'lineages',sum(bool(r['lineage']) for r in rows),flush=True)
    return dict(profiles=profiles,extended=extended,grafts=rows,attempts=attempts)

def run_search(z):
    pool=[];seen=set()
    for label,rs in [('extended',z['extended']),('grafts',z['grafts'])]:
        candidates=sorted(enumerate(rs),key=lambda x:(-x[1]['max_active'],-x[1]['splits'],x[1]['peak'],x[0]))
        n=0
        for i,r in candidates:
            if r['status'] not in ('population_cap','round_cap'):continue
            sig=(r['peak'],r['max_active'],r['splits'],len(r['trace']))
            if sig in seen:continue
            seen.add(sig);pool.append((label,i,r));n+=1
            if n==4:break
    D=ready(phase_roots()[0][2]);rows=[]
    for label,i,r in pool:
        P=ready(r['initial']);T=join(P,D);x=search3(P,T,10,100);x.update(family=label,index=i);rows.append(x);print('search',label,i,x['status'],x['stats'],flush=True)
    # Escalate two distinct families selected by the number of actual depth-three
    # inverse witnesses; keep the initial tier for matched comparisons.
    adaptive=[]
    for family in ('extended','grafts'):
        candidates=[r for r in rows if r['family']==family and r['status']=='capped']
        if not candidates:continue
        r=max(candidates,key=lambda v:(v['stats'].get('frontier_3',0),v['stats'].get('frontier_2',0),-v['index']))
        x=search3(ready(r['initial']),ready(r['target']),12,240);x.update(family=family,index=r['index']);adaptive.append(x);print('adaptive',family,r['index'],x['status'],x['stats'],flush=True)
    c=controls3();print('controls',len(c),flush=True)
    return dict(searches=rows,adaptive=adaptive,controls=c)

if __name__=='__main__':
    import sys
    task=sys.argv[1];z=run_screen() if task=='screen' else run_search(read('g195_screen.json'))
    open('g195_'+task+'.json','w').write(json.dumps(z,separators=(',',':'))+'\n')
