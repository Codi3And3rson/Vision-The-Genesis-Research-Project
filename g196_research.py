"""G-196: binary species-balance bottlenecks, causal signatures and indexed split suffixes.
All graph construction is offline. Every accepted execution uses native rewrites.
"""
from g195_research import *
from g195_audit import replay_screen

ANN=('gamma-gamma','delta-delta')

def balance(a,b,splits=1,waste=0,connected=0):
    """Necessary binary-only interaction bound. splits counts required surviving splits;
    waste counts additional binary-pair split+extinction events, connected annihilations
    are disjoint from them. INF for incompatible parity or epsilon-bearing vectors.
    """
    assert a[2]==b[2]==0 and min(splits,waste,connected)>=0
    g,d=b[0]-a[0],b[1]-a[1]
    if (g-d)%2:return INF
    diff=(d-g)//2 # A_gamma-A_delta
    h=(g+d)//2
    A=max(abs(diff),splits+2*waste+connected,-h)
    A+=(A-diff)%2
    return h+2*A

def profile(r,rounds=24,popcap=192):
    u=ready(r['initial']);initial=u.state();root=canon(u);t=[];rows=[];events=[];tot=Counter();status='round_cap';seen={root:0};cycle=None;returns=[]
    for i in range(rounds):
        ps=u.active_pairs()
        if not ps:status='normal';break
        if len(u.agents)+2*len(ps)>popcap:status='population_cap';break
        before=species(u);rc=Counter();kinds=Counter()
        for p in ps:
            old=len(components(u));rule=u.rewrite(*p);t.append(list(p));rc[rule]+=1;cs=components(u);change=len(cs)-old
            if rule in ANN:kinds['split' if change>0 else 'extinct' if change<0 else 'connected']+=1
            if change:
                events.append(dict(step=len(t),rule=rule,change=change,sizes=sorted(map(len,cs)),species=sorted(species(component(u,c)) for c in cs)))
            if change>0:
                for c in cs:
                    if len(c)==len(initial['agents']) and canon(component(u,c))==root:returns.append(len(t))
        tot.update(rc);after=species(u);assert after[2]==0
        expected=tuple(before[j]+sum(rc[name]*RULE_VECTORS[k][j] for k,name in enumerate(('gamma-delta','gamma-gamma','delta-delta','epsilon-epsilon','gamma-epsilon','delta-epsilon'))) for j in range(3));assert after==expected
        # Bound using disjoint actual rule events: split, extinction, connected.
        assert balance(before,after,splits=kinds['split'],waste=0,connected=kinds['connected']+kinds['extinct'])<=len(ps)
        nxt=u.active_pairs();ac=Counter('-'.join(sorted((u.agents[a],u.agents[b]))) for a,b in nxt)
        rows.append(dict(species=after,counts=dict(rc),ann=dict(kinds),components=sorted(map(len,components(u))),active=dict(ac)))
        if len(u.agents)<=32:
            key=canon(u)
            if key in seen:status='cycle';cycle=[seen[key],i+1];break
            seen[key]=i+1
    # canonical identity independent of labels, computed once per endpoint
    return dict(initial=initial,final=u.state(),trace=t,rounds=rows,events=events,returns=returns,status=status,cycle=cycle,totals=dict(tot))

def signature(r):
    return json.dumps(r['rounds'],sort_keys=True,separators=(',',':'))

def run_profiles():
    z=read('g195_screen.json');out=[]
    for group in ('extended','grafts'):
        for i,r in enumerate(z[group]):
            if r['status'] not in ('population_cap','round_cap'):continue
            x=profile(r);x.update(group=group,index=i);out.append(x)
        print('profiles',group,len(out),Counter(r['status'] for r in out),flush=True)
    sigs={signature(r) for r in out};ends={canon(ready(r['final'])) for r in out};print('signatures',len(sigs),'endpoints',len(ends),flush=True)
    return dict(rows=out,signatures=len(sigs),endpoints=len(ends))

def waste_pair(u,ids):
    if len(ids)!=2:return None
    w=component(u,ids);ps=w.active_pairs()
    if len(ps)!=1 or len(set(w.agents.values()))!=1 or next(iter(w.agents.values())) not in ('gamma','delta'):return None
    v=Universe.from_state(w.state());v.rewrite(*ps[0]);assert not v.agents
    return list(ps[0])

def macro_index(best,budget):
    """Index native prefixes of new suffix types. C=connected binary annihilation;
    W=split off one verified two-agent binary waste, then erase it. A=productive split.
    No deletion or host rewiring; intermediate states retain actual fuel and IDs.
    """
    ix=collections.defaultdict(list);st=Counter()
    for k,(s,t) in best.items():
        if len(t)+2>budget:continue
        u=Universe.from_state(s)
        for p in u.active_pairs():
            v=Universe.from_state(s);rule=v.rewrite(*p);st['macro_trials']+=1
            if rule not in ANN:continue
            cs=components(v);seq=[list(p)];typ=None
            if len(cs)==1:typ='C'
            elif len(cs)==2 and len(t)+3<=budget:
                for ids in cs:
                    pair=waste_pair(v,ids)
                    if pair is None:continue
                    v.rewrite(*pair);seq.append(pair);st['waste_erasures']+=1;typ='W';break
            if typ is None or len(components(v))!=1:continue
            key=canon(v);ix[key].append((k,typ,seq,v.state()));st['indexed_'+typ]+=1
    return ix,st

def suffix_cw(T,best,budget):
    ix,st=macro_index(best,budget);tk=canon(T);tc=species(T);inventories={species(ready(v)) for entries in ix.values() for _,_,_,v in entries};hits=[];seen=set();cs=components(T);ea=[e for e in edges(T) if e[0][0] in cs[0]];eb=[e for e in edges(T) if e[0][0] in cs[1]]
    for sp in ('gamma','delta'):
        pc=tuple(x-y for x,y in zip(tc,RULE_VECTORS[RULE[sp+'-'+sp]]));n=len(ea)*len(eb)*8;st['possible']+=n
        if pc not in inventories:st['inventory_skipped']+=n;continue
        for e,f,x,y,swap in product(ea,eb,(0,1),(0,1),(0,1)):
            ee=e[::-1] if x else e;ff=f[::-1] if y else f
            if swap:ee,ff=ff,ee
            Q,p=inverse_ann(ready(T.state()),sp,ee,ff);assert len(components(Q))==1;w=ready(Q.state());assert w.rewrite(*p)==sp+'-'+sp and canon(w)==tk;st['split_verified']+=1
            qk=canon(Q)
            if qk in seen:continue
            seen.add(qk)
            for k,typ,seq,state in ix.get(qk,[]):
                s,prefix=best[k];v=Universe.from_state(s);tr=list(prefix)
                for q in seq:v.rewrite(*q);tr.append(q)
                assert v.state()==state
                lift(v,Q.state(),set(v.agents),[list(p)],tr);assert canon(v)==tk and len(tr)<=budget
                hits.append(dict(prefix_key_index=list(best).index(k),prefix=len(prefix),kind=typ,trace=tr,final=v.state()));st['hits_'+typ]+=1
    return dict(stats=dict(st),hits=hits)

def forward_cw_audit(T,best,budget):
    """Independent direct enumeration of C,A and W,A suffixes from retained states."""
    tk=canon(T);expected=set();st=Counter()
    for i,(k,(s,t)) in enumerate(best.items()):
        u=Universe.from_state(s)
        if len(t)+2>budget:continue
        for p in u.active_pairs():
            v=Universe.from_state(s);r=v.rewrite(*p);st['first']+=1
            if r not in ANN:continue
            cs=components(v);paths=[]
            if len(cs)==1:paths.append(('C',v.state()))
            elif len(cs)==2 and len(t)+3<=budget:
                for q in v.active_pairs():
                    if not any(set(q)==c and len(c)==2 for c in cs):continue
                    w=Universe.from_state(v.state());rr=w.rewrite(*q);st['erase_trials']+=1
                    if rr in ANN and len(w.agents)==len(v.agents)-2 and len(components(w))==1:paths.append(('W',w.state()))
            for typ,state in paths:
                for q in Universe.from_state(state).active_pairs():
                    w=Universe.from_state(state);rr=w.rewrite(*q);st['last']+=1
                    if rr in ANN and canon(w)==tk:expected.add((i,typ))
    return expected,dict(st)

def controls_cw():
    T=join(ready(phase_roots()[0][2]),ready(phase_roots()[2][2]));inv,_=invert(T,split=True);Q=ready(next(iter(inv.values()))[0]);ci,_=invert(Q);C=ready(next(s for s,p,r in ci.values() if r in ANN))
    W=Universe(capacity=10000,fuel=1000000);a=W.new_agent('gamma');b=W.new_agent('gamma');W.connect((a,0),(b,0));W.connect((a,1),(b,1));W.connect((a,2),(b,2));assert waste_pair(W,{a,b})
    wi,_=invert(join(Q,W),split=True);R=ready(next(s for s,p,r in wi.values() if r in ANN));return [(C,T,2,'C'),(R,T,3,'W')]

def search_case(P,T,budget,cap,label,index):
    best,counts,fs=forward(P,species(T),budget,cap);x=suffix_cw(T,best,budget);actual={(h['prefix_key_index'],h['kind']) for h in x['hits']};expect,au=forward_cw_audit(T,best,budget);assert actual==expect,(actual,expect)
    for h in x['hits']:
        v=ready(P.state());
        for p in h['trace']:v.rewrite(*p)
        assert v.state()==h['final'] and canon(v)==canon(T)
    return dict(initial=ready(P.state()).state(),target=T.state(),label=label,index=index,budget=budget,cap=cap,states=len(best),forward=fs,audit=au,**x,status='hit' if x['hits'] else 'capped' if fs.get('omitted') else 'restricted_negative')

def run_search(z):
    selected=[];seen=set();D=ready(phase_roots()[0][2]);rows=[]
    for group in ('extended','grafts'):
        cohort=sorted([(i,r) for i,r in enumerate(z['rows']) if r['group']==group and r['status'] in ('population_cap','round_cap')],key=lambda p:(-sum(e['change']>0 for e in p[1]['events']),-len(p[1]['trace']),p[0]))
        n=0
        for i,r in cohort:
            sig=signature(r)
            if sig in seen:continue
            seen.add(sig);P=ready(r['initial']);x=search_case(P,join(P,D),10,120,group,i);rows.append(x);print('search',group,i,x['status'],x['stats'],flush=True);n+=1
            if n==4:break
    for i,(P,T,b,kind) in enumerate(controls_cw()):
        x=search_case(P,T,b,50,'control',i);assert any(h['kind']==kind and h['prefix']==0 for h in x['hits']);rows.append(x);print('control',kind,x['stats'],flush=True)
    return dict(rows=rows)

if __name__=='__main__':
    import sys
    mode=sys.argv[1];z=run_profiles() if mode=='profiles' else run_search(read('g196_profiles.json'));open('g196_'+mode+'.json','w').write(json.dumps(z,separators=(',',':'))+'\n')
