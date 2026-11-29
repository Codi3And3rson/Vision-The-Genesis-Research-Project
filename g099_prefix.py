"""Literal all-order prefix audit for balanced burst candidates."""
from g099_burst import *

def audit_prefix(initial):
    u=Universe.from_state(initial);orig={(1,2),(3,4)};counts=Counter();ends=set();examples={};visits=0
    def rec(v,seq,rs,originals):
        nonlocal visits
        visits+=1
        ps=v.active_pairs();new=[p for p in mixed(v) if p not in originals]
        if new:
            good=not originals and rs=={'gamma-delta':2,'gamma-gamma':1,'delta-delta':1}
            status='protected' if good else 'premature'
            counts[status]+=1
            if good:ends.add(canon(v))
            examples.setdefault(status,dict(pairs=seq,state=v.state()));return
        if not ps or len(seq)>=4:
            status='quiescent' if not ps else 'late';counts[status]+=1;examples.setdefault(status,dict(pairs=seq,state=v.state()));return
        for p in ps:
            w=fork(v);r=w.rewrite(*p);rr=rs.copy();rr[r]+=1
            rec(w,seq+[p],rr,originals-{p})
    rec(u,[],Counter(),orig)
    return dict(counts=dict(counts),visits=visits,boundaries=len(ends),all_protected=set(counts)=={'protected'},exact_return=set(counts)=={'protected'} and ends=={canon(u)},examples=examples)

def experiment():
    rows=[];stats=Counter();c=Counter();cross=Counter()
    for i,r in enumerate(load('g099_exhaustive.json')['strict']):
        a=audit_prefix(r['initial']);stats['records']+=1;stats['visits']+=a['visits'];stats['all_protected']+=a['all_protected'];stats['exact_return']+=a['exact_return'];stats['unique_protected_boundary']+=a['all_protected'] and a['boundaries']==1;c.update(a['counts']);cross[(str(a['all_protected']),r['classification']['status'])]+=1;rows.append(dict(index=i,**a))
    out=dict(stats=dict(stats),counts=dict(c),cross={':'.join(k):v for k,v in cross.items()},rows=rows);save('g099_prefix.json',out);print(out['stats'],out['counts'],out['cross'])
if __name__=='__main__':experiment()
