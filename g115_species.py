"""Species-resolved safe-batch polynomial and exact return constraints."""
from g115_polynomial import *
from itertools import product

def color(u,p):
    a,b=p
    return 0 if u.agents[a]!=u.agents[b] else 1 if u.agents[a]=='gamma' else 2

def base(counts):return {x:comb(counts[0],x[0])*comb(counts[1],x[1])*comb(counts[2],x[2]) for x in product(*(range(n+1) for n in counts))}
def convolution(a,b):
    r=Counter()
    for x,v in a.items():
        for y,w in b.items():r[tuple(i+j for i,j in zip(x,y))]+=v*w
    return dict(r)
class Species(Solver):
    def __init__(self,u):
        super().__init__(u);self.colors=tuple(color(u,p) for p in self.ps)
    def counts(self,V):return tuple(sum(self.colors[i]==j for i in V) for j in range(3))
    def solve(self,V=None,E=None):
        if V is None:V,E=self.V,self.edges
        key=V,E
        if key in self.cache:return self.cache[key]
        self.stats['calls']+=1
        if E and not E[0]:r={}
        elif not E:r=base(self.counts(V))
        else:
            touched=frozenset().union(*E);iso=V-touched
            if iso:r=convolution(base(self.counts(iso)),self.solve(touched,E))
            elif len(E)==1:
                r=base(self.counts(V));del r[self.counts(V)]
            else:
                C=set(E[0]);changed=True
                while changed:
                    old=len(C)
                    for e in E:
                        if C&e:C.update(e)
                    changed=len(C)!=old
                C=frozenset(C)
                if C!=V:r=convolution(self.solve(C,tuple(e for e in E if e<=C)),self.solve(V-C,tuple(e for e in E if not e<=C)))
                else:
                    v=max(V,key=lambda v:(sum(v in e for e in E),-v));a=self.solve(*self.split(V,E,v,False));b=self.solve(*self.split(V,E,v,True));c=self.colors[v]
                    r=add(a,{tuple(t+(i==c) for i,t in enumerate(x)):n for x,n in b.items()})
        self.cache[key]=r;return r
    def unrank(self,counts,k):
        counts=tuple(counts);assert 0<=k<self.solve().get(counts,0)
        V,E=self.V,self.edges;out=[]
        while V:
            v=min(V);X,Y=self.split(V,E,v,False);n=self.solve(X,Y).get(counts,0)
            if k<n:V,E=X,Y
            else:
                k-=n;V,E=self.split(V,E,v,True);out.append(self.ps[v]);counts=tuple(t-(i==self.colors[v]) for i,t in enumerate(counts));assert k<self.solve(V,E).get(counts,0)
        assert counts==(0,0,0) and k==0;return tuple(out)

def survey():
    from g111_validate import records
    sources=[(name,i,r) for name,i,r in records() if len(r['initial']['agents'])<=4 or i%5==0]
    sources += [('target',i,r) for i,r in enumerate(read('g112_target.json')['rows']) if i%5==0]
    c=Counter();examples=[]
    for name,i,r in sources:
        u=clone(r['initial']);ps=u.active_pairs()
        if len(ps)<2:continue
        s=Species(u);P=s.solve();q=Counter();expected=Counter({(0,0,0):1});groups={}
        for b in subsets(ps):
            v,_=predict(u,b);c['checked']+=1
            if passive(v)[0]:continue
            key=tuple(sum(color(u,p)==j for p in b) for j in range(3));expected[key]+=1;groups.setdefault(key,set()).add(b)
            diff=Counter(v.agents.values());diff.subtract(u.agents.values());m,g,d=key
            assert diff['gamma']==m-2*g and diff['delta']==m-2*d
        assert P==expected
        for (m,g,d),v in P.items():q[m,g+d]+=v
        assert q==Solver(u).solve()
        c['roots']+=1;c['coefficients']+=len(P)
        for key,bs in groups.items():
            m,g,d=key
            if m==g+d:c['population_balanced']+=len(bs)
            if m==2*g==2*d:
                c['species_balanced']+=len(bs);assert {s.unrank(key,k) for k in range(len(bs))}==bs;c['unranked_species_balanced']+=len(bs)
                if len(examples)<8:
                    b=s.unrank(key,0);v,births=predict(u,b);native(u,b,v,births);examples.append(dict(initial=u.state(),batch=b,terminal=v.state(),counts=key))
    return dict(stats=dict(c),examples=examples)
if __name__=='__main__':
    r=survey();write('g115_species.json',r);print(r['stats'],flush=True)
