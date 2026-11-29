"""Independent full-quota mask enumeration, with reversed native replay."""
from g200_masks import *
from itertools import product

def audit():
    c=next(r for r in read('g199_recovery_24.json')['rows'] if r['index']==103 and r['step']==9);A,T=ready(c['A']),ready(c['P']);q=(10,2,6,3,6,0);f,reg=frontier6(A,q,1000,1000);pr=propagate(f);rm=[int(x,16) for x in f['rule_masks']];deps=[int(x,16) for x in f['deps']];av=int(pr['available_mask'],16);must=int(pr['mandatory_mask'],16);assert must==0
    def subsets(k,n):
        return [sum(1<<i for i in s) for s in combinations([i for i in range(len(deps)) if av&rm[k]&(1<<i)],n)]
    # Cartesian product of exact nonmixed selections, independent of group order.
    groups=[subsets(k,q[k]) for k in range(1,6)];out=set();st=Counter();mix=rm[0]
    for parts in product(*groups):
        st['nonmixed_combinations']+=1;mask=sum(parts);closure=mask
        for i in range(len(deps)):
            if mask&(1<<i):closure|=deps[i]
        if closure&~av or closure&~mix!=mask or (closure&mix).bit_count()>q[0]:continue
        rest=[i for i in range(len(deps)) if av&mix&~closure&(1<<i)]
        for extra in combinations(rest,q[0]-(closure&mix).bit_count()):
            s=closure|sum(1<<i for i in extra);st['mixed_combinations']+=1
            if all(not s&(1<<i) or not deps[i]&~s for i in range(len(deps))):out.add(s)
    ix={tuple(e):i for i,e in enumerate(f['events'])};target=canon(T);results=[]
    for s in sorted(out):
        u=Tagged(Universe.from_state(f['initial']),reg);left=s;tr=[]
        while left:
            p=next((p for p in reversed(u.u.active_pairs()) if u.event(p) in ix and left&(1<<ix[u.event(p)])),None)
            if p is None:break
            i=ix[u.event(p)];u.step(p);left^=1<<i;tr.append(list(p))
        hit=not left and canon(u.u)==target;assert not hit;results.append(dict(mask=hex(s),completed=not left,trace=tr));st['native_trials']+=len(tr)
    a=read('g200_masks.json')['rows'][0]['result']['stats'];assert len(out)==a['full_masks'] and sum(r['completed'] for r in results)==a['executed'];return dict(stats=dict(st),masks=results)
if __name__=='__main__':
    z=audit();open('g200_mask_audit.json','w').write(json.dumps(z,separators=(',',':'))+'\n');print(z['stats'],len(z['masks']),sum(x['completed'] for x in z['masks']))
