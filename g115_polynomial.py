"""Exact safe-batch count polynomial by deletion/contraction of forbidden cuts."""
from g114_cuts import *
from math import comb

def minimize(es):
    out=[]
    for e in sorted(set(es),key=lambda e:(len(e),tuple(sorted(e)))):
        if not any(f<=e for f in out):out.append(e)
    return tuple(out)
def add(a,b):
    r=Counter(a);r.update(b);return dict(r)
def mul(a,b):
    r=Counter()
    for (i,j),v in a.items():
        for (k,l),w in b.items():r[i+k,j+l]+=v*w
    return dict(r)
def binom(m,a):return {(i,j):comb(m,i)*comb(a,j) for i in range(m+1) for j in range(a+1)}
class Solver:
    def __init__(self,u):
        self.ps=tuple(u.active_pairs());self.mixed=frozenset(i for i,(a,b) in enumerate(self.ps) if u.agents[a]!=u.agents[b]);self.V=frozenset(range(len(self.ps)))
        idx={p:i for i,p in enumerate(self.ps)};self.edges=minimize(frozenset(idx[p] for p in e) for e in cuts(u)[0]);self.stats=Counter();self.cache={}
    def split(self,V,E,v,on):return V-{v},minimize((e-{v} if on else e) for e in E if on or v not in e)
    def solve(self,V=None,E=None):
        if V is None:V,E=self.V,self.edges
        key=V,E
        if key in self.cache:self.stats['cache_hit']+=1;return self.cache[key]
        self.stats['calls']+=1
        if E and not E[0]:r={}
        elif not E:r=binom(len(V&self.mixed),len(V-self.mixed))
        else:
            touched=frozenset().union(*E);iso=V-touched
            if iso:r=mul(binom(len(iso&self.mixed),len(iso-self.mixed)),self.solve(touched,E));self.stats['isolated']+=len(iso)
            elif len(E)==1:
                r=binom(len(V&self.mixed),len(V-self.mixed));del r[len(V&self.mixed),len(V-self.mixed)];self.stats['single_cut']+=1
            else:
                C=set(E[0]);changed=True
                while changed:
                    old=len(C)
                    for e in E:
                        if C&e:C.update(e)
                    changed=len(C)!=old
                C=frozenset(C)
                if C!=V:
                    r=mul(self.solve(C,tuple(e for e in E if e<=C)),self.solve(V-C,tuple(e for e in E if not e<=C)));self.stats['factor']+=1
                else:
                    v=max(V,key=lambda v:(sum(v in e for e in E),-v));self.stats['branch']+=1
                    a=self.solve(*self.split(V,E,v,False));b=self.solve(*self.split(V,E,v,True));m=int(v in self.mixed)
                    r=add(a,{(i+m,j+1-m):n for (i,j),n in b.items()})
        self.cache[key]=r;return r
    def unrank(self,m,a,k):
        assert 0<=k<self.solve().get((m,a),0)
        V,E=self.V,self.edges;out=[]
        while V:
            v=min(V);X,Y=self.split(V,E,v,False);n=self.solve(X,Y).get((m,a),0)
            if k<n:V,E=X,Y
            else:
                k-=n;V,E=self.split(V,E,v,True);out.append(self.ps[v]);m-=int(v in self.mixed);a-=int(v not in self.mixed)
                assert k<self.solve(V,E).get((m,a),0)
        assert (m,a,k)==(0,0,0);return tuple(out)
def survey():
    from g111_validate import records
    sources=[(name,i,r) for name,i,r in records() if len(r['initial']['agents'])<=4 or i%5==0]
    sources += [('target',i,r) for i,r in enumerate(read('g112_target.json')['rows']) if i%5==0]
    c=Counter();examples=[];fam=[]
    for name,i,r in sources:
        u=clone(r['initial']);ps=u.active_pairs()
        if len(ps)<2:continue
        s=Solver(u);p=s.solve();expected=Counter({(0,0):1});groups={}
        for b in subsets(ps):
            c['subset_checks']+=1;v,_=predict(u,b)
            if not passive(v)[0]:
                m=sum(u.agents[x]!=u.agents[y] for x,y in b);key=m,len(b)-m;expected[key]+=1;groups.setdefault(key,set()).add(b)
        assert p==expected;c['roots']+=1;c['coefficients']+=len(p);c['safe_nonempty']+=sum(p.values())-1;c['balanced']+=sum(v for (m,a),v in p.items() if m==a and m>0)
        for (m,a),bs in groups.items():
            recovered={s.unrank(m,a,k) for k in range(len(bs))};assert recovered==bs;c['unranked']+=len(bs)
        c.update(s.stats)
        if len(examples)<12 and any(m==a and m for m,a in p):examples.append(dict(initial=u.state(),coefficients=[[m,a,v] for (m,a),v in sorted(p.items())]))
    for h in (False,True):
        for k in (8,32,128,512):
            u,ps=trap(k,h);s=Solver(u);p=s.solve();assert sum(p.values())==2**len(ps)-1
            if k<=128:
                for m,a in {(0,k-1),(int(h),k-1)}:
                    if p.get((m,a),0):
                        for j in {0,p[m,a]-1}:b=s.unrank(m,a,j);assert not weight(cuts(u)[1],b)
            fam.append(dict(hybrid=h,k=k,arity=len(ps),safe_including_empty=str(sum(p.values())),coefficients=len(p),stats=dict(s.stats)))
    return dict(stats=dict(c),examples=examples,families=fam)
if __name__=='__main__':
    r=survey();write('g115_polynomial.json',r);print(r['stats'],flush=True)
