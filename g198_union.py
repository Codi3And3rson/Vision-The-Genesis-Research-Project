"""Relaxed annihilation-cone union feasibility. No graph deletion or rewiring."""
from g198_research import *
from itertools import combinations

def union_test(f,pr,cap=200000):
    assert f['status']=='saturated' and pr['status']=='open'
    rm=[int(x,16) for x in f['rule_masks']];deps=[int(x,16) for x in f['deps']];q=f['quota'];av=int(pr['available_mask'],16);must=int(pr['mandatory_mask'],16)
    # Only mixed events give birth in the binary kernel. Thus annihilation
    # birth cones consist exclusively of mixed events.
    assert all(d&~rm[0]==0 for d in deps)
    groups=[[deps[i] for i in range(len(deps)) if (1<<i)&av&rm[k]] for k in (1,2)]
    assert all(len(g)>=q[i+1] for i,g in enumerate(groups));n=0;seen=set();capped=False
    # Every possible selection must have a union of mixed ancestors no larger
    # than the mixed quota. Repeated equal cones count as distinct events.
    def search(mask):
        nonlocal n,capped
        if mask in seen:return False
        if n>=cap:capped=True;return False
        seen.add(mask);n+=1
        if mask.bit_count()>q[0]:return False
        cand=[]
        for g,need in zip(groups,q[1:]):
            have=sum(d&~mask==0 for d in g)
            if have>=need:continue
            opts=[d|mask for d in g if d&~mask and (d|mask).bit_count()<=q[0]]
            if len(opts)+have<need:return False
            cand.append((len(set(opts)),sorted(set(opts),key=lambda m:(m.bit_count(),m))))
        if not cand:return True
        # Any feasible completion must add at least one cone from any deficient group.
        for nxt in min(cand)[1]:
            if search(nxt):return True
            if capped:return False
        return False
    ok=search(must&rm[0]);return dict(status='relaxed_feasible' if ok else 'capped' if capped else 'quota_impossible',nodes=n,cap=cap)

def run():
    out=[]
    for name in ('g198_recovery.json','g198_deep.json'):
        for r in read(name)['rows']:
            for y in r['rows']:
                if y['status']!='capped':continue
                f=y['frontier'];z=union_test(f,y['propagation']);out.append(dict(profile=r['profile'],quota=f['quota'],result=z));print(r['profile'],f['quota'],z,flush=True)
    open('g198_union.json','w').write(json.dumps(dict(rows=out),separators=(',',':'))+'\n')
if __name__=='__main__':run()
