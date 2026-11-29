"""Full-quota event-mask search with native greedy replay; no prefix permutations."""
from g200_research import *
from math import comb

def full_masks(f,reg,T,pr,cap=200000):
    q=tuple(f['quota']);rm=[int(x,16) for x in f['rule_masks']];deps=[int(x,16)|(1<<i) for i,x in enumerate(f['deps'])];av=int(pr['available_mask'],16);must=int(pr['mandatory_mask'],16);target=canon(T);ix={tuple(e):i for i,e in enumerate(f['events'])};st=Counter();hit=None;capped=False
    order=sorted(range(6),key=lambda k:comb((rm[k]&av).bit_count(),q[k]));seen=set()
    def replay(mask):
        nonlocal hit
        u=Tagged(Universe.from_state(f['initial']),reg);left=mask;tr=[]
        while left:
            p_i=next(((p,ix[u.event(p)]) for p in u.u.active_pairs() if u.event(p) in ix and left&(1<<ix[u.event(p)])),None)
            if p_i is None:st['nonexecutable']+=1;return
            p,i=p_i;u.step(p);left^=1<<i;tr.append(list(p));st['native_trials']+=1
        st['executed']+=1
        if canon(u.u)==target:hit=dict(trace=tr,final=u.u.state(),mask=hex(mask))
    def visit(level,mask):
        nonlocal capped
        if capped or hit:return
        key=(level,mask)
        if key in seen:return
        if len(seen)>=cap:capped=True;return
        seen.add(key);st['nodes']+=1
        if not fits(counts(mask,rm),q) or mask&~av:return
        if level==6:
            assert counts(mask,rm)==q;st['full_masks']+=1;replay(mask);return
        k=order[level];need=q[k]-(mask&rm[k]).bit_count();available=[i for i in range(len(deps)) if (1<<i)&rm[k]&av&~mask]
        for choices in combinations(available,need):
            new=mask;st['combinations']+=1
            for i in choices:new|=deps[i]
            if fits(counts(new,rm),q) and not new&~av:visit(level+1,new)
            if hit or capped:return
    visit(0,must)
    return dict(status='hit' if hit else 'capped' if capped else 'bounded_negative',stats=dict(st),hit=hit)

def run():
    out=[];old={(r['index'],r['step']):r for r in read('g199_recovery_24.json')['rows']}
    for r in read('g200_recovery.json')['rows']:
        for x in r['rows']:
            if x['status']!='capped':continue
            c=old[(r['index'],r['step'])];A,T=ready(c['A']),ready(c['P']);f,reg=frontier6(A,tuple(x['frontier']['quota']),1000,1000);assert f==x['frontier'];pr=propagate(f);res=full_masks(f,reg,T,pr);out.append(dict(index=r['index'],step=r['step'],quota=f['quota'],result=res));print('full mask',res,flush=True)
    controls=[]
    for r in read('g199_audit.json')['controls']:
        A,T=ready(r['initial']),ready(r['target']);hits=[];st=Counter()
        for q in quotas6(species(A),species(T),r['depth']):
            f,reg=frontier6(A,q,3000,3000);pr=propagate(f)
            if pr['status']=='quota_impossible':continue
            res=full_masks(f,reg,T,pr);assert res['status']!='capped';st.update(res['stats']);
            if res['status']=='hit':hits.append(list(q))
        assert sorted(hits)==sorted(r['hits']);controls.append(dict(hits=len(hits),stats=dict(st)))
    return dict(rows=out,controls=controls)
if __name__=='__main__':
    z=run();open('g200_masks.json','w').write(json.dumps(z,separators=(',',':'))+'\n')
