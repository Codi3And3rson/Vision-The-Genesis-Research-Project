"""G-200: mandatory-event normalization and controlled edge switches."""
from g199_audit import *
from itertools import combinations

def forced_cut(f,reg,P,pr,cap=4000):
    assert f['status']=='saturated' and pr['status']=='open'
    q=tuple(f['quota']);rm=[int(x,16) for x in f['rule_masks']];deps=[int(x,16) for x in f['deps']];av=int(pr['available_mask'],16);must=int(pr['mandatory_mask'],16);ix={tuple(e):i for i,e in enumerate(f['events'])};target=canon(P);st=Counter();seen=set();todo=deque([(f['initial'],None,0,[])]);hit=None;omitted=0
    def choices(u,mask):
        out=[]
        for p in u.u.active_pairs():
            e=u.event(p);i=ix.get(e)
            if i is None:continue
            bit=1<<i;assert not mask&bit and not deps[i]&~mask
            if av&bit and fits(counts(mask|bit|must,rm),q):out.append((p,i,e))
        return out
    while todo:
        s,tags,mask,trace=todo.popleft();u=Tagged(Universe.from_state(s),reg)
        if tags is not None:u.tags=tags.copy()
        while True:
            opts=choices(u,mask);forced=next((o for o in opts if must&(1<<o[1])),None)
            if forced is None:break
            p,i,e=forced;assert u.step(p)==e;mask|=1<<i;trace=trace+[list(p)];st['forced']+=1
        if mask in seen:st['duplicates']+=1;continue
        if len(seen)>=cap:omitted+=1;continue
        seen.add(mask);st['expanded']+=1
        if counts(mask,rm)==q:
            assert not must&~mask;st['full']+=1
            if canon(u.u)==target:hit=dict(trace=trace,final=u.u.state());break
            continue
        for p,i,e in opts:
            v=Tagged(Universe.from_state(u.u.state()),reg);v.tags=u.tags.copy();assert v.step(p)==e;st['optional']+=1
            todo.append((v.u.state(),v.tags,mask|1<<i,trace+[list(p)]))
    return dict(status='hit' if hit else 'capped' if omitted else 'bounded_negative',states=len(seen),stats=dict(st),omitted=omitted,hit=hit)

def recovery():
    out=[];old=read('g199_recovery_24.json')['rows'];ref=read('g199_refine.json')['rows'];closed={(x['index'],x['step'],tuple(x['quota'])) for x in ref if x['cut']['status']=='bounded_negative'}
    for r in old:
        A,P=ready(r['A']),ready(r['P']);rows=[];prior={tuple(x['frontier']['quota']):x for x in r['rows']}
        for q in quotas6(species(A),species(P),28):
            if q in prior:continue
            f,reg=frontier6(A,q,1000,1000);pr=un=x=None;status='capped';steps=audit_frontier6(f)
            if f['status']=='saturated':
                pr=propagate(f)
                if pr['status']=='quota_impossible':status='negative'
                else:
                    un=union6(f,pr)
                    if un['status']=='quota_impossible':status='negative'
                    else:
                        x=forced_cut(f,reg,P,pr,4000);status='negative' if x['status']=='bounded_negative' else x['status']
            rows.append(dict(frontier=f,propagation=pr,union=un,cut=x,status=status,audit_steps=steps))
        assert all(x['status']=='negative' or (r['index'],r['step'],tuple(x['frontier']['quota'])) in closed for x in r['rows'])
        out.append(dict(index=r['index'],step=r['step'],prior=len(prior),rows=rows));print('recovery',r['index'],r['step'],Counter(x['status'] for x in rows),flush=True)
        open('g200_recovery.json','w').write(json.dumps(dict(rows=out),separators=(',',':'))+'\n')
    return out

def switch(P,e,f,orientation):
    v=ready(P.state());cut(v,e);cut(v,f)
    if orientation:f=f[::-1]
    v.connect(e[0],f[0]);v.connect(e[1],f[1]);return v

def redesign():
    z=read('g199_screen.json');shared=read('g199_audit.json')['shared'];rng=random.Random(200001);seen={canon(ready(r['initial'])) for r in z['rows']};rows=[];bank={};root_ids=sorted({r['index'] for r in shared});attempts=0
    for idx in root_ids:
        P=ready(z['rows'][idx]['initial']);es=edges(P);active={tuple(sorted(((a,0),(b,0)))) for a,b in P.active_pairs()};opts=list(combinations(es,2));rng.shuffle(opts)
        for group in ('active_edge','other_edges'):
            admitted=0
            for e,f in opts:
                if (e in active or f in active)!=(group=='active_edge'):continue
                for flip in (0,1):
                    v=switch(P,e,f,flip);attempts+=1
                    if len(components(v))!=1 or not v.active_pairs():continue
                    k=canon(v)
                    if k in seen:continue
                    seen.add(k);r=profile6(v,12,128);r.update(source=idx,group=group,intervention=[e,f,flip],family=group)
                    for s in r['splits']:
                        keys=[]
                        for child in s['children']:
                            ck=canon(ready(child))
                            if ck not in bank:bank[ck]=dict(index=len(bank),**classify(child))
                            keys.append(bank[ck]['index'])
                        s['branches']=keys
                    rows.append(r);admitted+=1
                    if admitted==6:break
                if admitted==6:break
            assert admitted==6,(idx,group,admitted)
        print('redesign',idx,len(rows),len(bank),flush=True)
    return dict(rows=rows,branches=list(bank.values()),attempts=attempts)

def control():
    out=[]
    for r in read('g199_audit.json')['controls']:
        A,T=ready(r['initial']),ready(r['target']);hits=set();stats=Counter()
        for q in quotas6(species(A),species(T),r['depth']):
            f,reg=frontier6(A,q,3000,3000);assert f['status']=='saturated';pr=propagate(f)
            if pr['status']=='quota_impossible':continue
            a=exact_cut(f,reg,T,pr,3000);b=forced_cut(f,reg,T,pr,3000);assert a['status']==b['status'] and b['status']!='capped';stats['baseline']+=a['states'];stats['forced']+=b['states'];stats['forced_events']+=b['stats'].get('forced',0)
            if b['hit']:
                hits.add(q);v=Universe.from_state(f['initial']);
                for p in b['hit']['trace']:v.rewrite(*p)
                assert canon(v)==canon(T)
        assert hits=={tuple(q) for q in r['hits']};out.append(dict(stats=dict(stats),hits=len(hits)))
    matched=[]
    for r in read('g199_recovery_24.json')['rows']:
        A,T=ready(r['A']),ready(r['P'])
        for x in r['rows']:
            if not x['cut']:continue
            f,reg=frontier6(A,tuple(x['frontier']['quota']),800,768);assert f==x['frontier'];pr=propagate(f);a=x['cut'];b=forced_cut(f,reg,T,pr,1000)
            assert not (a['status']=='bounded_negative' and b['status']=='hit');assert b['status']!='hit'
            matched.append(dict(index=r['index'],step=r['step'],quota=f['quota'],baseline=a,normalised=b))
    return dict(controls=out,matched=matched)

if __name__=='__main__':
    import sys
    mode=sys.argv[1]; fn={'redesign':redesign,'control':control,'recovery':recovery}[mode];z=fn()
    if mode!='recovery':open('g200_'+mode+'.json','w').write(json.dumps(z,separators=(',',':'))+'\n')
