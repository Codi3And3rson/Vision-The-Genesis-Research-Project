from g198_research import *

def canonical_cut(f,reg,P,pr,cap=10000):
    q=f['quota'];rm=[int(x,16) for x in f['rule_masks']];av=int(pr['available_mask'],16);must=int(pr['mandatory_mask'],16);ix={tuple(e):i for i,e in enumerate(f['events'])};root=Tagged(Universe.from_state(f['initial']),reg);target=canon(P);st=Counter();seen={(canon(root.u),(0,0,0))};todo=deque([(root.u.state(),root.tags,0,[])]);hit=None;table=relaxed_reverse(species(P),sum(q),True)
    while todo:
        s,tags,mask,trace=todo.popleft();u=Tagged(Universe.from_state(s),reg);u.tags=tags.copy();st['expanded']+=1
        if len(trace)==sum(q):
            assert counts(mask,rm)==tuple(q) and not must&~mask;st['full_quota_cuts']+=1
            if canon(u.u)==target:hit=dict(trace=trace,final=u.u.state());break
            continue
        for p in u.u.active_pairs():
            e=u.event(p);i=ix.get(e)
            if i is None:continue
            bit=1<<i;new=mask|bit
            if not av&bit or not fits(counts(new|must,rm),q):st['quota_pruned']+=1;continue
            v=Tagged(Universe.from_state(s),reg);v.tags=tags.copy();assert v.step(p)==e;st['native_trials']+=1
            if component_bound(v.u,P,table)>sum(q)-len(trace)-1:st['component_pruned']+=1;continue
            k=(canon(v.u),counts(new,rm))
            if k in seen:st['duplicate_topologies']+=1;continue
            if len(seen)>=cap:st['omitted']+=1;continue
            seen.add(k);todo.append((v.u.state(),v.tags,new,trace+[list(p)]))
    return dict(status='hit' if hit else 'capped' if st['omitted'] else 'bounded_negative',states=len(seen),stats=dict(st),hit=hit)

def refine():
    cs={r['case']['profile']:r['case'] for r in read('g197_evidence.json')['rows']};out=[]
    for name in ('g198_recovery.json','g198_deep.json'):
        for r in read(name)['rows']:
            c=cs[r['profile']];A,P=ready(c['A']),ready(c['parent'])
            for y in r['rows']:
                if y['status']!='capped':continue
                f,reg=frontier(A,y['frontier']['quota'],2400,3600);assert f==y['frontier'];pr=propagate(f);x=canonical_cut(f,reg,P,pr,4000);out.append(dict(profile=r['profile'],quota=f['quota'],result=x));print(r['profile'],f['quota'],x['status'],x['states'],x['stats'],flush=True)
                open('g198_refined.json','w').write(json.dumps(dict(rows=out),separators=(',',':'))+'\n')
    # Extend the fair horizon only for the linear-growing capped branch.
    c=cs[337];f=fair_probe(ready(c['A']),len(c['split_rounds']),roundcap=64,popcap=1024);print('337 fair',len(f['rows']),f['excluded_through'],len(f['trace']),flush=True);open('g198_fair.json','w').write(json.dumps(dict(profile=337,fair=f),separators=(',',':'))+'\n')
if __name__=='__main__':refine()
