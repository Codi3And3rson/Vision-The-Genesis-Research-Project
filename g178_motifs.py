"""Targeted inverse-annihilation motif creation, four exterior endpoints."""
from g178_fixed import *

def possible(u,sp,ex,ey):
    # ex,ey are the exterior partners of each inserted agent in aux 1,2 order.
    cut=set(ex+ey)
    def one(x,y):
        (a,t),(b,s)=x
        if a==b or t!=s or t not in (1,2) or u.agents[a]==sp or u.agents[b]==sp:return False
        p,q=(a,3-t),(b,3-t)
        if y==(p,q):return True
        if p in cut or q in cut:return False
        (z,j),(w,k)=u.wires[p],u.wires[q]
        return z==w and j==1 and k==2 and u.agents[z]==sp
    return one(ex,ey) or one(ey,ex)

def motif_descriptions(u,left,K):
    ws=wires(u);oriented=[e for w in ws for e in (w,w[::-1])]
    for i,sp in enumerate(('gamma','delta'),1):
        if not left[i]:continue
        c=int(sp=='delta');good={e:all(cls(u,p)==1-c for p in e) for e in oriented}
        for e in oriented:
            for f in oriented:
                if e==f or e==f[::-1]:continue
                k=2-int(good[e])-int(good[f])
                if k>K:continue
                x=(e[0],f[0]);y=(f[1],e[1]) if i==1 else (e[1],f[1])
                if possible(u,sp,x,y):yield i,k,e,f

def motif_options(u,left,K,rng,samples,stats):
    # Retain random exploration, but supply candidates specifically capable of creating a motif.
    yield from options(u,left,K,rng,samples)
    ds=list(motif_descriptions(u,left,K));stats['motif_descriptions']+=len(ds)
    for i,k,e,f in rng.sample(ds,min(8,len(ds))):
        v,p=inverse_ann(u,('gamma','delta')[i-1],e,f)
        assert any(set(p)&set(b) for b in blocks(v))
        stats['targeted_inverses']+=1;yield i,k,v,p

def audit():
    rng=random.Random(178444);stats=collections.Counter()
    states,_=phase_states();roots=[clone(s) for s in states[::8]]+[random_root(rng,n) for n in (2,4,6,8) for _ in range(4)]
    for u in roots:
        expected=set(motif_descriptions(u,(0,1,1),2));found=set();ws=wires(u)
        for i,sp in enumerate(('gamma','delta'),1):
            c=int(sp=='delta')
            for e,f in itertools.permutations(ws,2):
                k=sum(not all(cls(u,p)==1-c for p in z) for z in (e,f))
                for a,b in itertools.product((False,True),repeat=2):
                    x=e[::-1] if a else e;y=f[::-1] if b else f
                    v,p=inverse_ann(u,sp,x,y);has=any(set(p)&set(b) for b in blocks(v));stats['descriptions_audited']+=1
                    if has:found.add((i,k,x,y))
        assert found==expected,(len(found),len(expected),list(found-expected)[:1],list(expected-found)[:1]);stats['motif_descriptions']+=len(found);stats['roots']+=1
    return dict(stats)

if __name__=='__main__':
    print(audit(),flush=True)
