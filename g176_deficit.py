"""Whole-target signature deficit bounds in a finite causal quota box."""
from g175_research import *
import heapq

def demand(C):return {k:v for k,v in C.target.items() if v and k[0]!='rule'}
def loss(C,m,d=None):
    if d is None:d=demand(C)
    return sum(max(0,v-sum(m&r==r and not m&f for r,f in C.groups[k])) for k,v in d.items())

def packing(C,cap=60,group_size=4):
    d=demand(C);clipped={k:min(v,len(C.groups[k])) for k,v in d.items()};base=sum(d[k]-v for k,v in clipped.items());keys=sorted((k for k,v in clipped.items() if v),key=lambda k:(len(C.groups[k])/clipped[k],k));A=Compatibility(C);cores=[];stats=collections.Counter()
    for i in range(0,len(keys),group_size):
        b={k:clipped[k] for k in keys[i:i+group_size]};z=A.check(b,cap);stats.update(z['stats']);stats[z['status']]+=1
        if z['status']=='excluded':cores.append(list(b.items()))
    return dict(base=base,lower=base+len(cores),cores=cores,stats=dict(stats))

def optimize(C,cap=80,packed=None,policy="guided",seed=176):
    """Best-first partition of quota-feasible causal ideals. Bounds valid at cap."""
    d=demand(C);pack=packing(C) if packed is None else packed;rng=random.Random(seed)
    groups=[(mask,d[k],k) for mask,v,k in C.g if k in d]
    best=loss(C,0,d);witness=0;queue=[];stats=collections.Counter();seen=set()
    def add(y,n):
        nonlocal best,witness
        yy=y;nn=n
        for i in bits(y):yy|=C.cl[i]
        for i in bits(n):nn|=C.desc[i]
        y,n=yy,nn
        if y&n or any(a>b for a,b in zip(C.h.counts(y),C.q)):return
        if (y,n) in seen:return
        seen.add((y,n));stats['evaluations']+=1
        possible=C.ta
        for i in bits(y):possible&=~C.forb[i]
        for i in bits(n):possible&=~C.req[i]
        for j in bits(possible):
            r,f=C.terms[j]
            if any(a>b for a,b in zip(C.h.counts(y|r),C.q)):possible&=~(1<<j)
        lo=max(pack['lower'],sum(max(0,v-(mask&possible).bit_count()) for mask,v,k in groups))
        val=loss(C,y,d)
        if val<best:best=val;witness=y
        if lo>=best:return
        left=C.all&~(y|n)
        if not left:return
        heapq.heappush(queue,(lo,val,y,n))
    add(0,0)
    while queue and stats['nodes']<cap and queue[0][0]<best:
        lo,val,y,n=heapq.heappop(queue);stats['nodes']+=1
        left=C.all&~(y|n);score=collections.Counter()
        for k,v in d.items():
            if sum(y&r==r and not y&f for r,f in C.groups[k])>=v:continue
            for r,f in C.groups[k]:
                if r&n or f&y:continue
                for i in bits(r&left):score[i]+=1
        i=max(bits(left),key=lambda i:(score[i],-(C.cl[i]&left).bit_count(),-i)) if policy=="guided" else rng.choice(list(bits(left)));b=1<<i
        add(y|b,n);add(y,n|b)
    lower=min(best,queue[0][0]) if queue else best
    assert pack['lower']<=lower<=best
    return dict(lower=lower,upper=best,exact=lower==best,mask=witness,stats=dict(stats),packing=pack,mass=sum(d.values()),cap=cap)

def verify_witness(C,R,z):
    u,tr,_=C.h.replay(R,z['mask']);d=demand(C);s=signatures(u);assert sum(max(0,v-s[k]) for k,v in d.items())==z['upper'];return tr

def audit():
    rows=[]
    for row in load('g169_audit.json')['rows']:
        R=clone(row['root']);q=tuple(row['q']);h,_=quota_wave(R,q);o=Paths(R,h);seen={0};todo=[0];full=[]
        while todo:
            m=todo.pop();c=h.counts(m)
            if c==q:full.append(m)
            for i,e in enumerate(h.events):
                if m>>i&1 or c[e['rule']]>=q[e['rule']] or e['closure']&~m!=1<<i:continue
                n=m|1<<i
                if n not in seen:seen.add(n);todo.append(n)
        if not full:continue
        m=min(full);P,_,_=h.replay(R,m)
        from g155_search import mutate
        for T in (P,mutate(random.Random(176+len(rows)),P) if len(P.agents)>=2 else P):
            K=o.defect(m)+(phi(P)-phi(T))//4
            if K<0 or (phi(P)-phi(T))%4:continue
            C=Constraints(R,T,K);assert C.q==q
            native=[]
            for j in sorted(seen):
                u,_,_=h.replay(R,j);s=signatures(u);native.append(sum(max(0,v-s[k]) for k,v in demand(C).items()))
            expected=min(native);z=optimize(C,3000);assert z['lower']<=expected<=z['upper'];verify_witness(C,R,z)
            rows.append(dict(root=R.state(),target=T.state(),K=K,ideals=len(seen),expected=expected,result=z))
    return rows
