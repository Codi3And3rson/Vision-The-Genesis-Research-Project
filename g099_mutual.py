"""Two-color cleanup barriers; constructive initial nets, native-only execution.
A positive recurrence requires exact closure, not a preferred schedule.
"""
from g098_barriers import *
from g064_recurrence import matchings
from g098_refine import search
from g096_closure import audit as closure

# One mixed pair, one old delta cleaner, one old gamma cleaner.
def base(n,i,j,tail=()):
    u=Universe(capacity=512,fuel=1000000)
    for k in ('gamma','delta','delta','gamma',*tail):u.new_agent(k)
    u.connect((1,0),(2,0));u.connect((1,i),(3,0));u.connect((2,j),(4,0))
    return u

def free(u):return [(a,p) for a,k in u.agents.items() for p in range(ARITY[k]+1) if (a,p) not in u.wires]
def mixed(u):return [p for p in u.active_pairs() if kind(u,p)=={'gamma','delta'}]
def fork(u):return Universe.from_state(u.state())
def local(u,i,j):
    """Native square: both cleanup pairs persist; inspect next mixed interactions."""
    v=fork(u);v.rewrite(1,2);b=u.next_id;dg=b+i-1;gg=b+2+j-1;ds=b+2-i;gs=b+4-j
    d=tuple(sorted((3,dg)));g=tuple(sorted((4,gg)));assert d in v.active_pairs() and g in v.active_pairs()
    a=fork(v);a.rewrite(*d);c=fork(v);c.rewrite(*g);assert g in a.active_pairs() and d in c.active_pairs()
    ms=[mixed(v),mixed(a),mixed(c)];a.rewrite(*g);c.rewrite(*d);assert canon(a)==canon(c)
    after=mixed(a);survivors=tuple(sorted((ds,gs)));assert a.agents[ds]=='delta' and a.agents[gs]=='gamma'
    # q's auxiliary j'=surviving gamma index; s's auxiliary i'=surviving delta index
    cross=a.wires.get((ds,3-j))==(gs,3-i);assert cross
    if survivors in after:assert directed_cycle(a)
    status='early' if any(ms) else ('mutual_sibling' if survivors in after else ('mutual_external' if after else 'no_mixed_after'))
    return dict(status=status,first=[(1,2),d,g],mixed_before=ms,mixed_after=after,survivors=survivors,terminal=a.state())

def candidates(n,attempts=600,seed=99001):
    seen=set();rng=random.Random(seed+n)
    if n==4:
        for i,j in itertools.product((1,2),repeat=2):
            v=base(n,i,j)
            for es in matchings(free(v),True):
                u=fork(v)
                for a,b in es:u.connect(a,b)
                k=canon(u)
                if k not in seen:seen.add(k);yield u,i,j
        return
    for t in range(attempts):
        i,j=rng.choice((1,2)),rng.choice((1,2));pool=('gamma','delta') if t%3 else ('gamma','delta','epsilon')
        u=base(n,i,j,[rng.choice(pool) for _ in range(n-4)])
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
            assert u.active_pairs()==[(1,2)]
            k=canon(u)
            if k not in seen:seen.add(k);yield u,i,j

def initial_dual(n,attempts=600,seed=99002):
    """Two serially forced color losses before the first mixed interaction."""
    rng=random.Random(seed+n);seen=set()
    for t in range(attempts if n>6 else 2):
        color=('gamma','delta')[t%2];oc=other(color)
        u=Universe(capacity=512,fuel=1000000)
        for k in [color,color,oc,oc,'gamma','delta']+[rng.choice(('gamma','delta','epsilon') if t%3==0 else ('gamma','delta')) for _ in range(n-6)]:u.new_agent(k)
        u.connect((1,0),(2,0));u.connect((1,1),(3,0));u.connect((2,2 if color=='gamma' else 1),(4,0));u.connect((3,1),(5,0));u.connect((4,2 if oc=='gamma' else 1),(6,0))
        if n==6:variants=matchings(free(u),True)
        else:
            avail=[p for p in free(u) if p[0]<=6]
            for a in range(7,n+1):
                opts=[(x,(a,p)) for x in avail for p in range(ARITY[u.agents[a]]+1) if x[1] or p]
                if not opts:break
                x,y=rng.choice(opts);u.connect(x,y);avail.remove(x);avail.extend((a,p) for p in range(ARITY[u.agents[a]]+1) if p!=y[1])
            else:
                es=[]
                for _ in range(len(avail)//2 if t%2==0 else rng.randrange(len(avail)//2+1)):
                    opts=[(a,b) for a,b in itertools.combinations(avail,2) if a[1] or b[1]]
                    if not opts:break
                    a,b=rng.choice(opts);es.append((a,b));avail.remove(a);avail.remove(b)
                variants=[es]
                # only enter variant loop on successful attachment
                for es in variants:
                    v=fork(u)
                    for a,b in es:v.connect(a,b)
                    k=canon(v)
                    if k not in seen:seen.add(k);yield v,color
            continue
        for es in variants:
            v=fork(u)
            for a,b in es:v.connect(a,b)
            k=canon(v)
            if k not in seen:seen.add(k);yield v,color

# An explicit native certificate catalogue, extended by G098's ten new witnesses.
EXTRA=[]
for r in load('g098_refined.json')['rows']+[load('g098_last.json')]:
    w=r.get('witness')
    if not w or w.get('status')!='pump':continue
    a=Universe.from_state(w['patch']);v=fork(a);rs=[v.rewrite(*p) for p in w['pairs']];assert embedding(a,v)
    root=next(x for p in a.active_pairs() if kind(a,p)=={'gamma','delta'} for x in p if a.agents[x]=='gamma')
    code,order=rooted(a,root);colors=[c for c in ('gamma','delta') if not any(s in (c+'-'+c,c+'-epsilon') for s in rs)]
    EXTRA.append(dict(patch=a.state(),pairs=w['pairs'],code=code,order=order,colors=colors,increment=w['increment']))
CAT.extend(EXTRA)

def classify(s,cap=48,steps=120,phases=24,color='gamma'):
    a=alternate(s,cap,steps,phases,color)
    if a['status']=='alternating_recurrence':a['closure']=closure(a['terminal'],bound=cap,limit=4000,trace=True)
    return a

def family(n,mode,attempts):
    rows=[];counts=Counter();ls=Counter();ph=Counter()
    for data in (candidates(n,attempts) if mode=='cleanup' else initial_dual(n,attempts)):
        u,*meta=data
        if mode=='cleanup':
            l=local(u,*meta);ls[l['status']]+=1;start=u.state();color='gamma'
        else:
            color=meta[0];v=fork(u);assert v.active_pairs()==[(1,2)];v.rewrite(1,2)
            if v.active_pairs()!=[(3,4)]:continue
            v.rewrite(3,4);assert (5,6) in mixed(v);l=None;start=u.state();color=other(color)
        a=classify(start,color=color);counts[a['status']]+=1;ph[len(a['phases'])]+=1
        rows.append(dict(initial=start,meta=meta,local=l,**a))
    d=dict(n=n,mode=mode,attempts=attempts,counts=dict(counts),local_counts=dict(ls),phase_counts=dict(ph),rows=rows);save(f'g099_{mode}_{n}.json',d);print(mode,n,len(rows),counts,ls,ph,flush=True)
if __name__=='__main__':
    import sys
    family(int(sys.argv[2]),sys.argv[1],int(sys.argv[3]))
