"""Balanced two-commutation burst search, no kernel or runtime topology edits."""
from g099_mutual import *

def burst_base(tail=()):
    u=Universe(capacity=512,fuel=1000000)
    for k in ('gamma','delta','gamma','delta',*tail):u.new_agent(k)
    u.connect((1,0),(2,0));u.connect((3,0),(4,0));return u

def burst_candidates(n,attempts=400):
    seen=set();rng=random.Random(99100+n)
    if n==4:
        v=burst_base()
        for es in matchings(free(v),True):
            u=fork(v)
            for a,b in es:u.connect(a,b)
            if len(rooted(u,1)[1])!=n:continue
            k=canon(u)
            if k not in seen:seen.add(k);yield u
        return
    for t in range(attempts):
        u=burst_base([rng.choice(('gamma','delta','epsilon') if t%3==0 else ('gamma','delta')) for _ in range(n-4)])
        # Join the two original active-pair components by one aux-aux edge.
        a=rng.choice([(i,j) for i in (1,2) for j in (1,2)]);b=rng.choice([(i,j) for i in (3,4) for j in (1,2)]);u.connect(a,b)
        avail=[p for p in free(u) if p[0]<=4]
        for a in range(5,n+1):
            opts=[(x,(a,p)) for x in avail for p in range(ARITY[u.agents[a]]+1) if x[1] or p]
            if not opts:break
            x,y=rng.choice(opts);u.connect(x,y);avail.remove(x);avail.extend((a,p) for p in range(ARITY[u.agents[a]]+1) if p!=y[1])
        else:
            for _ in range(len(avail)//2 if t%2==0 else rng.randrange(len(avail)//2+1)):
                opts=[(a,b) for a,b in itertools.combinations(avail,2) if a[1] or b[1]]
                if not opts:break
                a,b=rng.choice(opts);u.connect(a,b);avail.remove(a);avail.remove(b)
            k=canon(u)
            if k not in seen:seen.add(k);yield u

def burst(u):
    p,q=(1,2),(3,4);assert u.active_pairs()==[p,q]
    a=fork(u);a.rewrite(*p);b=fork(u);b.rewrite(*q)
    early=[x for x in mixed(a) if x!=q]+[x for x in mixed(b) if x!=p]
    a.rewrite(*q);b.rewrite(*p);assert canon(a)==canon(b)
    if early or mixed(a):return dict(status='early_mixed',after=a.state())
    # Enumerate every possible pair of one gamma and one delta annihilation.
    gs=[p for p in a.active_pairs() if all(a.agents[x]=='gamma' for x in p)]
    ds=[p for p in a.active_pairs() if all(a.agents[x]=='delta' for x in p)]
    if not gs or not ds:return dict(status='missing_barrier',after=a.state())
    cases=[]
    for g,d in itertools.product(gs,ds):
        x=fork(a);x.rewrite(*g);y=fork(a);y.rewrite(*d)
        early=bool(mixed(x) or mixed(y));x.rewrite(*d);y.rewrite(*g);assert canon(x)==canon(y)
        active=mixed(x);strict=not early and bool(active);ret=canon(x)==canon(u)
        cases.append(dict(g=g,d=d,early=early,after_mixed=active,strict=strict,exact_return=ret,cycle=directed_cycle(x),after=x.state()))
    strict=any(c['strict'] for c in cases);ret=any(c['strict'] and c['exact_return'] for c in cases)
    return dict(status='strict_return' if ret else 'strict_handoff' if strict else 'no_strict_handoff',cases=cases,after=a.state())

def run(n,attempts):
    rows=[];counts=Counter();cs=Counter()
    for u in burst_candidates(n,attempts):
        b=burst(u);counts[b['status']]+=1
        # Only potentially viable local balanced handoffs need full classification;
        # other statuses reject the local strict contract, not global boundedness.
        a=classify(u.state()) if b['status'] in ('strict_return','strict_handoff') else None
        if a:cs[a['status']]+=1
        rows.append(dict(initial=u.state(),local=b,classification=a))
    out=dict(n=n,attempts=attempts,counts=dict(counts),classifications=dict(cs),rows=rows);save(f'g099_burst_{n}.json',out);print(n,len(rows),counts,cs,flush=True)
if __name__=='__main__':
    import sys
    run(int(sys.argv[1]),int(sys.argv[2]))
