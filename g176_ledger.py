"""Full-rule-ledger and exact total-defect deficit optimization."""
from g176_deficit import *

def ledger(C,K,cap=100,packed=None):
    d=demand(C);p=packing(C) if packed is None else packed;groups=[(m,d[k]) for m,_,k in C.g if k in d];best=sum(d.values())+1;witness=None;queue=[];seen=set();stats=collections.Counter()
    def add(y,n):
        nonlocal best,witness
        for i in bits(y):y|=C.cl[i]
        for i in bits(n):n|=C.desc[i]
        if y&n or (y,n) in seen:return
        seen.add((y,n));stats['evaluations']+=1
        c=C.h.counts(y);maximum=C.h.counts(C.all&~n)
        if any(a>q or b<q for a,b,q in zip(c,maximum,C.q)):
            stats['quota_prunes']+=1;return
        if c==C.q:
            stats['full_ledgers']+=1
            if C.o.defect(y)==K:
                stats['correct_defect']+=1;v=loss(C,y,d)
                if v<best:best=v;witness=y
            return
        possible=C.ta
        for i in bits(y):possible&=~C.forb[i]
        for i in bits(n):possible&=~C.req[i]
        for j in bits(possible):
            r,f=C.terms[j]
            if any(a>b for a,b in zip(C.h.counts(y|r),C.q)):possible&=~(1<<j)
        lo=max(p['lower'],sum(max(0,v-(m&possible).bit_count()) for m,v in groups))
        # Potential total lower bound: partial ideal cannot accumulate negative defect.
        if C.o.defect(y)>K:
            stats['defect_prunes']+=1;return
        if lo>=best:return
        left=C.all&~(y|n)
        if left:heapq.heappush(queue,(lo, -y.bit_count(),y,n))
    add(0,0)
    while queue and stats['nodes']<cap and queue[0][0]<best:
        _,__,y,n=heapq.heappop(queue);stats['nodes']+=1;left=C.all&~(y|n)
        # Select the most quota-constrained rule; prefer an event with many dependents.
        c=C.h.counts(y);possible=C.h.counts(C.all&~n)
        candidates=[i for i in bits(left) if c[C.h.events[i]['rule']]<C.q[C.h.events[i]['rule']]]
        if not candidates:continue
        i=min(candidates,key=lambda i:(possible[C.h.events[i]['rule']]-C.q[C.h.events[i]['rule']],-(C.desc[i]&left).bit_count(),i));b=1<<i
        add(y|b,n);add(y,n|b)
    if witness is None:
        return dict(status='capped' if queue else 'no_ledger',lower=queue[0][0] if queue else None,upper=None,mask=None,stats=dict(stats),cap=cap)
    lower=min(best,queue[0][0]) if queue else best
    return dict(status='exact' if lower==best else 'capped',lower=lower,upper=best,mask=witness,stats=dict(stats),cap=cap)

def check(C,R,K,z):
    if z['mask'] is None:return
    assert C.h.counts(z['mask'])==C.q and C.o.defect(z['mask'])==K
    tr=verify_witness(C,R,z);u,_,_=C.h.replay(R,z['mask']);assert len(tr)==sum(C.q) and (len(tr)+phi(R)-phi(u))//4==K

def run():
    out=[];states,_=phase_states();D=clone(states[31]);rows=load('g176_results.json')['rows']
    for r in rows:
        R=clone(r['root']);T,_=product(R,D);C=Constraints(R,T,r['K']);p=packing(C);z=ledger(C,r['K'],100,p);check(C,R,r['K'],z);out.append(dict(family=r['family'],index=r['index'],result=z));print(r['family'],r['index'],z['status'],z['lower'],z['upper'],flush=True)
    audits=[]
    for r in load('g176_audit.json')['rows']:
        R=clone(r['root']);T=clone(r['target']);K=r['K'];C=Constraints(R,T,K);seen={0};todo=[0];values=[]
        while todo:
            m=todo.pop();c=C.h.counts(m)
            if c==C.q and C.o.defect(m)==K:
                u,_,_=C.h.replay(R,m);s=signatures(u);values.append(sum(max(0,v-s[k]) for k,v in demand(C).items()))
            for i,e in enumerate(C.h.events):
                if m>>i&1 or c[e['rule']]>=C.q[e['rule']] or e['closure']&~m!=1<<i:continue
                n=m|1<<i
                if n not in seen:seen.add(n);todo.append(n)
        z=ledger(C,K,3000);check(C,R,K,z);expected=min(values) if values else None
        assert (z['status']=='no_ledger' and expected is None) or (z['status']=='exact' and expected==z['lower']==z['upper']),(z,expected)
        audits.append(dict(root=r['root'],target=r['target'],K=K,expected=expected,ledger_ideals=len(values),result=z))
    save('g176_ledger.json',dict(rows=out,audits=audits));return out,audits
if __name__=='__main__':run()
