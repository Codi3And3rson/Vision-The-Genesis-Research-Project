"""Enumerate all short quota ideals and compare minimum signature budgets to native replay."""
from g172_reach import *

def run():
    rows=[];stats=collections.Counter()
    for r in load('g169_audit.json')['rows']:
        R=clone(r['root']);q=tuple(r['q']);h,_=quota_wave(R,q);o=Paths(R,h);seen={0};todo=[0];full=[]
        while todo:
            m=todo.pop();c=h.counts(m)
            if c==q:full.append(m)
            for i,e in enumerate(h.events):
                if m>>i&1 or c[e['rule']]>=q[e['rule']] or e['closure']&~m!=1<<i:continue
                n=m|1<<i
                if n not in seen:seen.add(n);todo.append(n)
        assert len(seen)==r['ideals'];stats['ideals']+=len(seen)
        if not full:continue
        f=min(full);P,_,_=h.replay(R,f);K=o.defect(f);C=Constraints(R,P,K);assert C.q==q
        base=quota(R,P,0);native={}
        for m in seen:
            u,_,_=h.replay(R,m);c=h.counts(m);k=max([0]+[(a-b+s-1)//s for a,b,s in zip(c,base,(2,1,1))]);v=(k,m.bit_count())
            for key in signatures(u):native[key]=min(native.get(key,v),v)
            stats['native_ideals']+=1
        keys={k for k in C.groups if k[0]!='rule'}|set(native)
        for key in keys:
            b=minimum_budget(C,key,base);assert (None if b is None else b[:2])==native.get(key),(r['label'],key,b,native.get(key));stats['minima_checks']+=1
        rows.append(dict(label=r['label'],K=K,ideals=len(seen),signatures=len(keys),reachable=len(native)))
    z=dict(stats=dict(stats),rows=rows);save('g172_audit.json',z);return z
if __name__=='__main__':print(json.dumps(run(),indent=2))
