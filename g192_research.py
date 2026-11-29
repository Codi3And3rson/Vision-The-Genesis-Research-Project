"""G-192: sampled multistage inverse repair and adaptive split synthesis."""
from g191_research import *
from collections import Counter

def diverse(bank,n):
    groups={}
    for k,(s,t) in bank.items():
        if not t:continue
        c=Counter(x[1] for x in s['agents']);sig=(len(s['agents']),c['epsilon'],c['gamma'],len(t));groups.setdefault(sig,[]).append((s,t))
    return [g[j] for j in range(max(map(len,groups.values()),default=0)) for _,g in sorted(groups.items()) if j<len(g)][:n]

def expand(bank,target,n,limit):
    out=dict(bank);stats=Counter();added=[]
    W=Universe(capacity=10000,fuel=1000000);a=W.new_agent('epsilon');b=W.new_agent('epsilon');W.connect((a,0),(b,0))
    for i,(s,t) in enumerate(diverse(bank,n)):
        A=ready(s);stats['seeds']+=1
        for waste in ((False,True) if i%3==0 else (False,)):
            T=join(A,W) if waste else A;inv,st=invert(T,split=waste);stats['verified_descriptions']+=st['native_verified'];stats['unique_incidences']+=len(inv)
            buckets={}
            for k,(ref,p,rule) in inv.items():
                if k not in out:buckets.setdefault(rule,[]).append((k,ref,p,rule))
            items=[g[j] for j in range(max(map(len,buckets.values()),default=0)) for _,g in sorted(buckets.items()) if j<len(g)][:limit]
            for k,ref,p,rule in items:
                v=ready(ref);v.rewrite(*p);trace=[p]
                if waste:
                    cs=components(v);ids=next(c for c in cs if mapping(A,component(v,c)));w=next(c for c in cs if c!=ids);pair=sorted(w);assert v.rewrite(*pair)=='epsilon-epsilon';trace.append(pair)
                else:ids=set(v.agents)
                lift(v,s,ids,t,trace);assert canon(v)==canon(target)
                out[k]=(ref,trace);added.append(dict(initial=ref,trace=trace,final=v.state(),rule=rule,waste=waste));stats['new']+=1;stats['waste_new']+=int(waste)
    return out,added,dict(stats)

def probe(P):
    u=ready(P.state());trace=[];stats=Counter();cache={};sig=[]
    for i in range(3):
        ps=u.active_pairs()
        if not ps:break
        for p in ps:u.rewrite(*p);trace.append(list(p))
        if len(components(u))!=1:contract(u,trace,stats,cache)
        sig.append([len(u.agents),len(u.active_pairs()),len(components(u))])
        if len(components(u))!=1 or len(u.agents)>48:break
    return dict(initial=P.state(),final=u.state(),trace=trace,signatures=sig,stats=dict(stats))

def candidates():
    src=read('g191_evidence.json')['rows'];screen=read('g188_screen.json')['rows'];pool=[(r['label'],r['initial']) for r in src if r['status']=='capped'];rng=random.Random(192001);ids=[i for i,r in enumerate(screen) if r['status'] in ('round_cap','population_cap')];rng.shuffle(ids);pool.extend((f'new:{i}',screen[i]['initial']) for i in ids[:48]);out=[];seen=set();endpoints=set()
    for label,s in pool:
        P=ready(s);k=canon(P)
        if k in seen:continue
        seen.add(k);p=probe(P);end=ready(p['final']);key=canon(end);eligible=len(components(end))==1 and bool(end.active_pairs());distinct=key not in endpoints
        if eligible:endpoints.add(key)
        p.update(label=label,eligible=eligible,distinct=distinct);out.append(p)
    eligible=[p for p in out if p['eligible'] and p['distinct']]
    selected=eligible[:12];sigs={tuple(map(tuple,p['signatures'])) for p in selected}
    for p in eligible[12:]:
        sig=tuple(map(tuple,p['signatures']))
        if sig in sigs:continue
        sigs.add(sig);selected.append(p)
        if len(selected)==20:break
    return out,selected

def lookup(X,T,bank,budget,memo,stats):
    k=canon(X);row=bank.get(k)
    if row is not None and len(row[1])<=budget:stats['bank_hits']+=1;return row
    if abs(len(X.agents)-len(T.agents))>2*budget:return None
    key=(k,canon(T),budget)
    if key not in memo:
        r=exact_branch(X,T,budget,48);memo[key]=(X.state(),r);stats['fallback_queries']+=1;stats['fallback_trials']+=r['stats'].get('trials',0);stats['fallback_capped']+=int(not r['complete'])
    s,r=memo[key]
    if r['trace'] is not None:stats['fallback_hits']+=1;return s,r['trace']
    return None

def search2(P,pb,Ds,dbanks,depth,cap,cache):
    root=ready(P.state());q=[(0,0,root.state(),[])];best={canon(root):0};serial=0;stats=Counter();memo={}
    while q:
        cost,_,s,t=heappop(q);u=ready(s)
        if cost!=best[canon(u)]:continue
        stats['expanded']+=1
        if cost>=depth:continue
        for pair in u.active_pairs():
            v=ready(s);v.rewrite(*pair);tt=t+[list(pair)];stats['native_trials']+=1;cs=components(v)
            if len(cs)==2:
                stats['split_checks']+=1;budget=min(6,depth-len(tt))
                for i,j in ((0,1),(1,0)):
                    A,B=component(v,cs[i]),component(v,cs[j]);a=lookup(A,P,pb,budget,memo,stats)
                    if a is None:continue
                    for di,D in enumerate(Ds):
                        b=lookup(B,D,dbanks[di],budget-len(a[1]),memo,stats)
                        if b is None:continue
                        w,tr,ls=apply_bank(v,[(cs[i],a),(cs[j],b)]);assert canon(w)==tuple(sorted(canon(P)+canon(D)))
                        return dict(status='hit',depth=depth,cap=cap,states=len(best),stats=dict(stats),hit=dict(trace=tt+tr,final=w.state(),daughter=di,repair=ls))
            if len(cs)!=1:contract(v,tt,stats,cache)
            if len(components(v))!=1 or len(tt)>depth:continue
            c=len(tt);k=canon(v)
            if len(v.agents)+2*(depth-c)<len(P.agents)+min(len(d.agents) for d in Ds):continue
            if c>=best.get(k,10**9):continue
            if k not in best and len(best)>=cap:stats['omitted']+=1;continue
            serial+=1;best[k]=c;heappush(q,(c,serial,v.state(),tt))
    return dict(status='capped' if stats['omitted'] or stats['fallback_capped'] else 'restricted_negative',depth=depth,cap=cap,states=len(best),stats=dict(stats),hit=None)

def controls(Ds,dbanks,added,ws):
    rows=[]
    for di,D in enumerate(Ds):
        for mode in (False,True):
            r=next(x for x in added[di] if x['waste']==mode and len(x['trace'])>=3);A=ready(r['initial']);T=join(A,A);inv,st=invert(T,split=True);ref,p,rule=next(iter(inv.values()));v=ready(ref);v.rewrite(*p);cs=components(v);assert len(cs)==2
            w,t,ls=apply_bank(v,[(c,dbanks[di][canon(component(v,c))]) for c in cs]);assert canon(w)==tuple(sorted(canon(D)+canon(D)))
            trace=[p]+t;boundary=w.state();new=[]
            for c in components(w):
                start=set(c);ids=start
                for _ in range(8):_,ids=lift(w,ws[di]['initial'],ids,ws[di]['pairs'],trace)
                assert not start&ids and canon(component(w,ids))==canon(D);new.append(sorted(ids))
            rows.append(dict(daughter=di,waste=mode,initial=ref,trace=trace,boundary=boundary,construction=1+sum(ls),repair=ls,final=w.state(),outputs=new))
    return rows

def run():
    ws=read('g064_results.json')['witnesses'];Ds=[ready(w['initial']) for w in ws];dbanks=[];added=[];bst=[]
    for D,w in zip(Ds,ws):
        b,_=phase_bank(w);bb,a,s=expand(b,D,12,16);dbanks.append(bb);added.append(a);bst.append(dict(base=len(b),size=len(bb),**s));print('daughter',bst[-1],flush=True)
    probes,selected=candidates();print('probes',len(probes),'selected',len(selected),flush=True)
    rows=[];cache={};parents=[]
    for p in selected:
        P=ready(p['initial']);b,_=parent_bank(P);pb,a,s=expand(b,P,4,12);parents.append(a)
        tier=[search2(P,pb,Ds,dbanks,10,100,cache)]
        if tier[0]['status']=='capped':tier.append(search2(P,pb,Ds,dbanks,14,240,cache))
        row=dict(label=p['label'],initial=P.state(),base=len(b),size=len(pb),expansion=s,tiers=tier);rows.append(row);print(row['label'],[(t['status'],t['states']) for t in tier],flush=True)
    c=controls(Ds,dbanks,added,ws);return dict(daughter_banks=bst,daughter_repairs=added,probes=probes,rows=rows,parent_repairs=parents,controls=c,extinction_certificates=list(cache.values()))
if __name__=='__main__':
    z=run();open('g192_evidence.json','w').write(json.dumps(z,separators=(',',':'))+'\n')
