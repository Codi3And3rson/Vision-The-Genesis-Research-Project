"""Exact event-mask constraints for closed binary indexed-port graph signatures.
No additional native rule. Positive targets are replayed using the founding kernel.
"""
from g170_frontier import *

def port_type(species,p):return (species[p[0]],p[1])
def edge_sig(species,a,b):return tuple(sorted((port_type(species,a),port_type(species,b))))
def signatures(u):
    s=collections.Counter(('edge',edge_sig(u.agents,a,b)) for a,b in wires(u))
    for a,sp in u.agents.items():s['star',sp,tuple(port_type(u.agents,u.wires[a,i]) for i in range(3))]+=1
    return s

class Constraints:
    def __init__(self,R,P,K):
        self.q=quota(R,P,K);assert min(self.q)>=0
        self.h,self.blocked=quota_wave(R,self.q);h=self.h;self.o=Paths(R,h);o=self.o
        self.n=len(h.events);self.all=(1<<self.n)-1;self.target=signatures(P)
        self.cl=[e['closure'] for e in h.events];self.desc=[sum(1<<j for j,c in enumerate(self.cl) if c>>i&1) for i in range(self.n)]
        self.groups=collections.defaultdict(list);incident=collections.defaultdict(list)
        def normalize(r,f):
            rr=0
            for i in bits(r):rr|=self.cl[i]
            if rr&f or any(a>b for a,b in zip(h.counts(rr),self.q)):return None
            return rr,f
        for a,b,r,f in o.wire_terms:
            z=normalize(r,f)
            if z is None:continue
            self.groups['edge',edge_sig(o.species,a,b)].append(z)
            incident[a].append((port_type(o.species,b),*z));incident[b].append((port_type(o.species,a),*z))
        for a,sp in o.species.items():
            for x,y,z in itertools.product(*(incident[a,i] for i in range(3))):
                term=normalize(x[1]|y[1]|z[1],x[2]|y[2]|z[2])
                if term is not None:self.groups['star',sp,(x[0],y[0],z[0])].append(term)
        for key in self.target:self.groups.setdefault(key,[])
        for j,q in enumerate(self.q):
            key=('rule',j);self.groups[key]=[(1<<i,0) for i in bits(h.rule_masks[j])];self.target[key]=q
        # Each term incidence is distinct; duplicate masks count with multiplicity.
        self.terms=[];self.g=[];self.req=[0]*self.n;self.forb=[0]*self.n
        for key,terms in self.groups.items():
            start=len(self.terms);self.terms.extend(terms);mask=((1<<len(terms))-1)<<start
            self.g.append((mask,self.target[key],key))
            for j,(r,f) in enumerate(terms,start):
                for i in bits(r):self.req[i]|=1<<j
                for i in bits(f):self.forb[i]|=1<<j
        self.g.sort(key=lambda g:(g[1]!=0,g[0].bit_count()))
        self.ta=(1<<len(self.terms))-1
    def counts(self,m):
        return collections.Counter({key:sum(m&r==r and not m&f for r,f in terms) for key,terms in self.groups.items()})
    def evaluate(self,m):
        return self.counts(m)==self.target
    def propagate(self,y,n,stats):
        while True:
            # Causal closure and its contrapositive.
            yy=y;nn=n
            for i in bits(y):yy|=self.cl[i]
            for i in bits(n):nn|=self.desc[i]
            y,n=yy,nn
            if y&n:stats['assignment_conflict']+=1;return None
            possible=self.ta;forced=self.ta
            for i in bits(y):possible&=~self.forb[i]
            for i in bits(n):possible&=~self.req[i]
            for i in bits(self.all^y):forced&=~self.req[i]
            for i in bits(self.all^n):forced&=~self.forb[i]
            yy,nn=y,n;pressure=[];unassigned=self.all&~(y|n)
            for mask,k,key in self.g:
                p=mask&possible;t=mask&forced;lo=t.bit_count();hi=p.bit_count()
                if not lo<=k<=hi:
                    stats['signature_conflict']+=1
                    if y==n==0:self.root_conflict=dict(signature=key,target=k,lower=lo,upper=hi)
                    return None
                if lo==hi:continue
                undec=p&~t
                if hi==k:
                    for j in bits(undec):r,f=self.terms[j];yy|=r;nn|=f
                elif lo==k:
                    for j in bits(undec):
                        r,f=self.terms[j];u=(r|f)&unassigned
                        if u.bit_count()==1:
                            if r&u:nn|=u
                            else:yy|=u
                # Branch on a term with few remaining literals and a tight constraint.
                if k!=0:pressure.append((min(k-lo,hi-k),undec.bit_count(),undec))
            if (yy,nn)==(y,n):return y,n,possible,forced,pressure
            stats['propagations']+=1;y,n=yy,nn
    def solve(self,R,P,K,cap=100000):
        stats=collections.Counter();seen=set();witness=None;complete=True;target=canon(P)
        def rec(y,n):
            nonlocal witness,complete
            if witness or not complete:return
            if stats['nodes']>=cap:complete=False;return
            stats['nodes']+=1
            p=self.propagate(y,n,stats)
            if p is None:return
            y,n,possible,forced,pressure=p
            if (y,n) in seen:stats['memo']+=1;return
            seen.add((y,n));left=self.all&~(y|n)
            if not left:
                assert self.evaluate(y) and self.h.counts(y)==self.q and self.o.defect(y)==K
                stats['signature_endpoints']+=1;u,tr,_=self.h.replay(R,y)
                assert signatures(u)==signatures(P) and phi(u)==phi(P)
                if canon(u)==target:witness=dict(mask=y,trace=tr,final=u.state())
                else:stats['nonisomorphic']+=1
                return
            # Branch first on variables occurring in the most constrained nonzero group.
            score=collections.Counter()
            for _,__,mask in sorted(pressure)[:4]:
                for j in bits(mask):
                    r,f=self.terms[j]
                    for i in bits((r|f)&left):score[i]+=1
            i=max(bits(left),key=lambda i:(score[i],(self.desc[i]&left).bit_count(),-i));b=1<<i
            rec(y,n|b);rec(y|b,n)
        self.root_conflict=None
        rec(0,0)
        return dict(root_conflict=self.root_conflict,K=K,q=self.q,events=self.n,groups=len(self.g),terms=len(self.terms),cap=cap,complete=complete,stats=dict(stats),witness=witness)

def solve(R,P,K,cap=100000):
    return Constraints(R,P,K).solve(R,P,K,cap)
