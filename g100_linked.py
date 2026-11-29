"""G100: direct causal second commutation, all-order four-rewrite renewal audit.
Graph assembly occurs only at initialization. All successors use the frozen kernel.
"""
import itertools,random,json,sys
from collections import Counter
from genesis_kernel import Universe, ARITY
from g064_recurrence import canon,rooted,matchings
from g095_cycle_growth import directed_cycle

def fork(u):return Universe.from_state(u.state())
def free(u):return [(a,p) for a,k in u.agents.items() for p in range(ARITY[k]+1) if (a,p) not in u.wires]
def mixed(u):return [p for p in u.active_pairs() if {u.agents[a] for a in p}=={'gamma','delta'}]
def make(kinds,edges):
    u=Universe(capacity=128,fuel=1000000)
    for k in kinds:u.new_agent(k)
    for a,b in edges:u.connect(a,b)
    return u

def templates(n):
    if n in (3,4):
        # Exhaustive connected, binary, sole initial mixed pair and direct external target.
        for a,i in itertools.product((1,2),(1,2)):
            k=('gamma','delta')[a-1]
            for tail in itertools.product(('gamma','delta'),repeat=n-3):
                yield make(('gamma','delta',k,*tail),[((1,0),(2,0)),((a,i),(3,0))])
    elif n==5:
        # First commutation enables one mixed successor and one cleanup of each color.
        for a,i,j in itertools.product((1,2),(1,2),(1,2)):
            k=('gamma','delta')[a-1]
            oc=('delta','gamma')[a-1]
            yield make(('gamma','delta',k,oc,k),[((1,0),(2,0)),((a,i),(3,0)),((a,3-i),(4,0)),((3-a,j),(5,0))])
    elif n==6:
        # Fixed orientation subset of the five-agent template, plus a binary agent.
        for k in ('gamma','delta'):
            yield make(('gamma','delta','gamma','delta','gamma',k),[((1,0),(2,0)),((1,1),(3,0)),((1,2),(4,0)),((2,1),(5,0))])

def candidates(n,attempts=0):
    seen=set()
    if not attempts:
        for v in templates(n):
            for es in matchings(free(v),True):
                if any(a[1]==b[1]==0 for a,b in es):continue
                u=fork(v)
                for a,b in es:u.connect(a,b)
                if len(rooted(u,1)[1])!=n:continue
                k=canon(u)
                if k not in seen:seen.add(k);yield u
    else:
        rng=random.Random(100000+n)
        for t in range(attempts):
            if t%2==0:
                v=rng.choice(list(templates(5)));kinds=[v.agents[a] for a in sorted(v.agents)];es=v.state()['wires'];u=make(kinds+[rng.choice(('gamma','delta')) for _ in range(n-5)],[(tuple(a),tuple(b)) for a,b in es]);start=6
            else:
                a,i=rng.choice((1,2)),rng.choice((1,2));u=make(['gamma','delta',('gamma','delta')[a-1]]+[rng.choice(('gamma','delta')) for _ in range(n-3)],[((1,0),(2,0)),((a,i),(3,0))]);start=4
            avail=[p for p in free(u) if p[0]<start]
            for a in range(start,n+1):
                opts=[(x,(a,p)) for x in avail for p in range(3) if x[1] or p]
                if not opts:break
                x,y=rng.choice(opts);u.connect(x,y);avail.remove(x);avail.extend((a,p) for p in range(3) if p!=y[1])
            else:
                for _ in range(len(avail)//2 if t%4<2 else rng.randrange(len(avail)//2+1)):
                    opts=[(a,b) for a,b in itertools.combinations(avail,2) if a[1] or b[1]]
                    if not opts:break
                    a,b=rng.choice(opts);u.connect(a,b);avail.remove(a);avail.remove(b)
                k=canon(u)
                if k not in seen:seen.add(k);yield u

def audit(u):
    """All paths until first next-burst exposure, failure, or four rewrites.
    Second mixed pair must be enabled immediately by first commutation and contain a newborn.
    Losses may commute with second commutation. Any premature third mixed exposure fails.
    """
    assert len(u.active_pairs())==1 and len(mixed(u))==1
    p0=u.active_pairs()[0]
    v=fork(u);v.rewrite(*p0);ms=mixed(v)
    if len(ms)!=1:return dict(status='multiple_second' if ms else 'no_second',visits=2)
    p=ms[0];assert any(a>=u.next_id for a in p)
    c=Counter();examples={};ends=set();visits=1;peak=len(v.agents)
    def rec(w,seq,counts):
        nonlocal visits,peak
        visits+=1;peak=max(peak,len(w.agents));ps=w.active_pairs();m=mixed(w)
        complete=counts=={'gamma-delta':2,'gamma-gamma':1,'delta-delta':1}
        status=None
        if counts['gamma-delta']==2 and m and not complete:status='early_third'
        elif counts['gamma-delta']==1 and any(q!=p for q in m):status='extra_second'
        elif complete:status='protected' if len(ps)==1 and len(m)==1 else 'bad_boundary'
        elif not ps:status='quiescent'
        elif len(seq)>=4:status='bad_balance'
        if status:
            c[status]+=1
            if status=='protected':ends.add(canon(w))
            examples.setdefault(status,dict(pairs=seq,terminal=w.state()));return
        for q in ps:
            x=fork(w);r=x.rewrite(*q);cc=counts.copy();cc[r]+=1
            rec(x,seq+[q],cc)
    rec(v,[p0],Counter({'gamma-delta':1}))
    good=c.get('protected',0);strict=set(c)=={'protected'} and len(ends)==1
    exact=bool(good) and canon(u) in ends
    return dict(status='strict_return' if strict and exact else 'strict_handoff' if strict else 'mixed_handoff' if good else 'no_handoff',visits=visits,peak=peak,counts=dict(c),boundaries=len(ends),exact=exact,examples=examples)

def experiment(n,attempts):
    counts=Counter();paths=Counter();visits=0;rows=[]
    for u in candidates(n,attempts):
        a=audit(u);counts[a['status']]+=1;paths.update(a.get('counts',{}));visits+=a['visits']
        rows.append(dict(initial=u.state(),status=a['status'],audit=a if 'handoff' in a['status'] or 'return' in a['status'] else None))
    out=dict(n=n,attempts=attempts,counts=dict(counts),paths=dict(paths),visits=visits,rows=rows)
    print(n,attempts,len(rows),counts,paths,visits,flush=True)
    with open(f'g100_linked_{n}_{attempts}.json','w') as f:json.dump(out,f,separators=(',',':'))
    return out
if __name__=='__main__':experiment(int(sys.argv[1]),int(sys.argv[2]))
