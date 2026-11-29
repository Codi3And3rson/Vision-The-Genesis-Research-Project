"""Exact quota-box lower-multiplicity compatibility of causal signature terms."""
from g172_reach import *
class Compatibility:
    def __init__(self,C):self.C=C;self.cache={}
    def fits(self,r):
        if r not in self.cache:self.cache[r]=all(a<=b for a,b in zip(self.C.h.counts(r),self.C.q))
        return self.cache[r]
    def check(self,demands,cap=1500):
        C=self.C;demands={k:v for k,v in demands.items() if v>0};stats=collections.Counter();seen=set();capped=False
        groups={k:list(collections.Counter(C.groups.get(k,[])).items()) for k in demands}
        def rec(r,f):
            nonlocal capped
            if (r,f) in seen:return None
            if stats['nodes']>=cap:capped=True;return None
            seen.add((r,f));stats['nodes']+=1
            choices=[];actual=True
            for k,d in demands.items():
                terms=groups[k];a=sum(w for (x,y),w in terms if x&r==x and not y&r)
                if a<d:actual=False
                guaranteed=0;possible=0;opts=[]
                for (x,y),w in terms:
                    if x&r==x and y&f==y:guaranteed+=w;possible+=w;continue
                    nr=r|x;nf=f|y
                    if nr&nf or not self.fits(nr):stats['incompatible_terms']+=1;continue
                    possible+=w;opts.append((nr,nf))
                if possible<d:stats['multiplicity_prunes']+=1;return None
                if guaranteed<d:choices.append((len(opts),-(d-guaranteed),opts))
            if actual:return r
            assert choices
            _,_,opts=min(choices,key=lambda x:x[:2]);opts=sorted(set(opts),key=lambda x:(x[0].bit_count(),x[1].bit_count(),x))
            for nr,nf in opts:
                ans=rec(nr,nf)
                if ans is not None:return ans
                if capped:return None
            return None
        m=rec(0,0)
        if m is not None:
            assert self.fits(m) and all(sum(m&r==r and not m&f for r,f in C.groups[k])>=v for k,v in demands.items())
        return dict(status='reachable' if m is not None else 'capped' if capped else 'excluded',mask=m,stats=dict(stats),demands=list(demands.items()))
def replay(C,R,z):
    if z['mask'] is None:return None
    u,tr,_=C.h.replay(R,z['mask']);s=signatures(u)
    assert all(s[freeze(k)]>=v for k,v in z['demands']);return dict(trace=tr,final=u.state())
def screen(R,P,K,limit=10,cap=1500):
    C=Constraints(R,P,K);A=Compatibility(C);keys=sorted((k for k,v in C.target.items() if v and k[0]!='rule'),key=lambda k:(len(C.groups[k])/C.target[k],len(C.groups[k]),k))[:limit]
    single=[];pairs=[];joint=[];good=[]
    for k in keys:
        v=C.target[k];a=A.check({k:1},cap);b=a if v==1 else A.check({k:v},cap)
        single.append(dict(key=k,need=v,one=a,full=b))
        if b['status']=='reachable':good.append(k)
    for a,b in itertools.combinations(good,2):pairs.append(A.check({a:C.target[a],b:C.target[b]},cap))
    for n in sorted({3,5,8,len(good)}):
        if 3<=n<=len(good):joint.append(A.check({k:C.target[k] for k in good[:n]},cap))
    bad=[z for z in pairs+joint if z['status']=='excluded']+[x['full'] for x in single if x['full']['status']=='excluded']
    pstat=collections.Counter();prop=C.propagate(0,0,pstat)
    result=dict(K=K,q=C.q,events=C.n,terms=len(C.terms),single=single,pairs=pairs,joint=joint,root_propagation_passed=prop is not None,excluded_by_compatibility=bool(bad))
    for z in [x['full'] for x in single]+pairs+joint:
        if z['mask'] is not None:replay(C,R,z)
    return result
