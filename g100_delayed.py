"""Two native cleanup barriers create the second mixed pair by boundary gluing."""
from g100_linked import *

def delayed_candidates():
    seen=set()
    for i,j,swap in itertools.product((1,2),(1,2),(False,True)):
        # The surviving wire between the two consumed children is spliced
        # through D cleaner aux j and G cleaner aux (3-i).
        base=make(('gamma','delta','delta','gamma','gamma','delta'),[((1,0),(2,0)),((1,i),(3,0)),((2,j),(4,0)),((3,j),(6 if swap else 5,0)),((4,3-i),(5 if swap else 6,0))])
        for es in matchings(free(base),True):
            if any(a[1]==b[1]==0 for a,b in es):continue
            u=fork(base)
            for a,b in es:u.connect(a,b)
            assert len(rooted(u,1)[1])==6 and u.active_pairs()==[(1,2)]
            k=canon(u)
            if k not in seen:seen.add(k);yield u

def audit_delayed(u):
    assert len(u.active_pairs())==1 and len(mixed(u))==1
    first=u.active_pairs()[0];v=fork(u);v.rewrite(*first);counts=Counter();examples={};ends=set();visits=1;peak=len(v.agents)
    def rec(w,seq,rs):
        nonlocal visits,peak
        visits+=1;peak=max(peak,len(w.agents));ps=w.active_pairs();m=mixed(w);status=None
        if rs=={'gamma-delta':2,'gamma-gamma':1,'delta-delta':1}:
            status='protected' if len(ps)==1 and len(m)==1 else 'bad_boundary'
        elif m and rs['gamma-delta']==1 and not (rs['gamma-gamma']==rs['delta-delta']==1):status='early_second'
        elif rs['gamma-delta']==1 and len(m)>1:status='multiple_second'
        elif not ps:status='quiescent'
        elif len(seq)>=4 or any(rs[k]>v for k,v in [('gamma-delta',2),('gamma-gamma',1),('delta-delta',1)]):status='bad_balance'
        if status:
            counts[status]+=1;examples.setdefault(status,dict(pairs=seq,terminal=w.state()))
            if status=='protected':ends.add(canon(w))
            return
        for q in ps:
            x=fork(w);r=x.rewrite(*q);rr=rs.copy();rr[r]+=1;rec(x,seq+[q],rr)
    rec(v,[first],Counter({'gamma-delta':1}));good=counts['protected'];strict=set(k for k,n in counts.items() if n)=={'protected'} and len(ends)==1
    exact=bool(good) and canon(u) in ends
    return dict(status='strict_return' if strict and exact else 'strict_handoff' if strict else 'mixed_handoff' if good else 'no_handoff',counts=dict(counts),boundaries=len(ends),exact=exact,visits=visits,peak=peak,examples=examples)

def run():
    rows=[];c=Counter();paths=Counter();visits=0
    for u in delayed_candidates():
        a=audit_delayed(u);c[a['status']]+=1;paths.update(a['counts']);visits+=a['visits'];rows.append(dict(initial=u.state(),status=a['status'],audit=a if 'handoff' in a['status'] or 'return' in a['status'] else None))
    out=dict(counts=dict(c),paths=dict(paths),visits=visits,rows=rows)
    with open('g100_delayed.json','w') as f:json.dump(out,f,separators=(',',':'))
    print(len(rows),c,paths,visits,flush=True)
if __name__=='__main__':run()
