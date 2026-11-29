"""Predict annihilation-induced mixed flow cycles without applying a rewrite.
Observer follows alternating old wire / splice paths through the removed pair.
The executable witness is always checked against the unchanged native kernel.
"""
from collections import Counter,deque
from g106_flow import directed,mixed_cycle,cycle_check,cycle_step,clone,mixed_pairs
from g106_macro import read,write,canon,normalize,audit
from g103_polarity import all_small,sign
from g104_defects import defect
from itertools import combinations

def splice(u,pair):
    a,b=pair;k=u.agents[a];assert k==u.agents[b] and k in ('gamma','delta') and u.wires[a,0]==(b,0)
    dead={a,b};m={}
    for i,j in ((1,2),(2,1)) if k=='gamma' else ((1,1),(2,2)):
        m[a,i]=(b,j);m[b,j]=(a,i)
    new=set()
    for x in sorted(m):
        e=u.wires.get(x)
        if e is None or e[0] in dead:continue
        # Enter at auxiliary port, take splice, then original wire; repeat.
        y=x;seen=set()
        while True:
            assert y not in seen;seen.add(y)
            z=u.wires.get(m[y])
            if z is None:break
            if z[0] not in dead:new.add(tuple(sorted((e,z))));break
            y=z
    return sorted(new)

def predict(u,pair):
    assert not mixed_pairs(u);dead=set(pair);out,_=directed(u)
    old={a:[e for e in es if e[1][0] not in dead] for a,es in out.items() if a not in dead}
    wires=splice(u,pair);new=[]
    for x,y in wires:
        s,t=sign(u.agents[x[0]],x[1]),sign(u.agents[y[0]],y[1])
        if s!=t:new.append((x,y) if s==1 else (y,x))
    def path(a,b):
        q=deque([a]);prev={a:None}
        while q and b not in prev:
            for e in old[q.popleft()]:
                v=e[1][0]
                if v not in prev:prev[v]=e;q.append(v)
        if b not in prev:return None
        es=[]
        while b!=a:e=prev[b];es.append(e);b=e[0][0]
        return es[::-1]
    mixed=[e for e in new if u.agents[e[0][0]]=='gamma' and u.agents[e[1][0]]=='delta']
    for e in mixed:
        a,b=e[0][0],e[1][0];r=path(b,a)
        if r is not None:return dict(mode='single',wires=wires,cycle=[e]+r,new=new,mixed=len(mixed))
    for e in mixed:
        a,b=e[0][0],e[1][0]
        for f in new:
            if f==e:continue
            r=path(b,f[0][0]);s=path(f[1][0],a)
            if r is not None and s is not None:
                # If paths intersect, a single-edge cycle would already exist.
                c=[e]+r+[f]+s
                assert len({x[0] for x,y in c})==len(c)
                return dict(mode='joint',wires=wires,cycle=c,new=new,mixed=len(mixed))
    return dict(mode='none',wires=wires,cycle=None,new=new,mixed=len(mixed))

def check(u,p):
    r=predict(u,p);v=clone(u);rule=v.rewrite(*p);dead=set(p)
    expected={tuple(sorted((x,y))) for x,y in u.wires.items() if x[0] not in dead and y[0] not in dead}|set(r['wires'])
    actual={tuple(sorted((x,y))) for x,y in v.wires.items()}
    assert actual==expected and bool(mixed_cycle(v))==bool(r['cycle'])
    if r['cycle']:cycle_check(v,r['cycle'])
    return r,v,rule

def local():
    # Exhaustive local labelled wirings for a designated same-type active pair,
    # up to two other binary agents. Connectedness not required.
    from g064_recurrence import matchings
    from genesis_kernel import Universe
    from itertools import product
    stats=Counter();examples={};hist=Counter()
    for k in ('gamma','delta'):
        for n in range(3):
            for tail in product(('gamma','delta'),repeat=n):
                base=Universe(capacity=8192,fuel=1000000)
                for t in (k,k)+tail:base.new_agent(t)
                base.connect((1,0),(2,0));ports=[(a,i) for a in base.agents for i in range(3) if (a,i) not in base.wires]
                for es in matchings(ports,True):
                    u=clone(base)
                    for x,y in es:u.connect(x,y)
                    if mixed_pairs(u):stats['excluded_mixed']+=1;continue
                    r,v,rule=check(u,(1,2));stats['checked']+=1;stats[r['mode']]+=1;hist[(rule,r['mixed'],r['mode'])]+=1
                    if r['mode']!='none':
                        c=r['cycle'];n0=len(v.agents)
                        for _ in range(4):c,_=cycle_step(v,c);stats['growth_rewrites']+=1
                        assert len(v.agents)==n0+8
                        examples.setdefault(r['mode'],dict(initial=u.state(),pair=(1,2),prediction=r))
    return dict(stats=dict(stats),hist=[dict(rule=k[0],mixed=k[1],mode=k[2],count=v) for k,v in sorted(hist.items())],examples=examples)

if __name__=='__main__':
    r=local();write('g107_local.json',r);print(r['stats'],flush=True)
