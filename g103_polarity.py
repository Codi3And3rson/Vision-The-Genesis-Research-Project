"""Port-polarity obstruction to bounded infinite reduction.
Gamma principal +, auxiliaries -; delta principal -, auxiliaries +.
Epsilon signs may be chosen freely but must match their attachment.
With all epsilons assigned the same sign, neither binary annihilation nor
EPS/EPS is possible. Mixed commutations preserve port signs at boundary;
 erasure creates two epsilons of the consumed epsilon's sign.
"""
from g103_equivalence import *
from g102_screen import screen

def sign(kind,port):
    assert kind in ('gamma','delta')
    return (1 if kind=='gamma' else -1)*(1 if port==0 else -1)

def polarized(u):
    # Binary wires must be opposite sign. If epsilon present, there must be
    # a consistent common epsilon sign. Free epsilons can be assigned either.
    required=set()
    for p,q in edges(u):
        a,b=u.agents[p[0]],u.agents[q[0]]
        if a==b=='epsilon':return False
        if a=='epsilon':required.add(-sign(b,q[1]))
        elif b=='epsilon':required.add(-sign(a,p[1]))
        elif sign(a,p[1])==sign(b,q[1]):return False
    return len(required)<=1

def all_small(n):
    seen=set()
    for kinds in product(('gamma','delta','epsilon'),repeat=n):
        ports=[(a,p) for a,t in enumerate(kinds,1) for p in range(ARITY[t]+1)]
        for es in matchings(ports,True):
            u=Universe(capacity=256,fuel=1000000)
            for t in kinds:u.new_agent(t)
            for p,q in es:u.connect(p,q)
            k=canon(u)
            if k not in seen:seen.add(k);yield u

def find_polar_or_terminal(s,depth=16,bound=24,limit=1200):
    u=fresh(s);k=canon(u);q=deque([(u,[])]);seen={k};c=Counter();unresolved=False
    while q:
        v,ps=q.popleft();c['expanded']+=1
        if not v.active_pairs():return dict(status='terminal',terminal=v.state(),pairs=ps,counts=dict(c))
        if polarized(v):return dict(status='polarized',terminal=v.state(),pairs=ps,counts=dict(c))
        if len(ps)==depth:c['depth_cut']+=1;continue
        for p in v.active_pairs():
            w=fork(v);w.rewrite(*p);c['edges']+=1
            if len(w.agents)>bound:c['population_cut']+=1;continue
            h=canon(w)
            if h in seen:continue
            if len(seen)>=limit:c['state_cut']+=1;continue
            seen.add(h);q.append((w,ps+[p]))
    return dict(status='unresolved',counts=dict(c))

def small2():
    rows=[];c=Counter()
    for n in (0,1,2):
        for u in all_small(n):
            r=find_polar_or_terminal(u.state());assert r['status']!='unresolved';r['initial']=u.state();rows.append(r);c[(n,r['status'])]+=1
    return rows,{str(k):v for k,v in c.items()}

def verify_polar_rules():
    # Exhaustively check all possible local active pairs in up to four agents,
    # restricting to a polarized predecessor; exact native forward rules.
    c=Counter();seen=set()
    for k,l in (('gamma','delta'),('gamma','epsilon'),('delta','epsilon')):
        for n in range(3):
            for tail in product(('gamma','delta','epsilon'),repeat=n):
                kinds=(k,l)+tail
                ports=[(a,p) for a,t in enumerate(kinds,1) for p in range(ARITY[t]+1) if (a,p) not in ((1,0),(2,0))]
                for es in matchings(ports,True):
                    u=Universe(capacity=256,fuel=1000000)
                    for t in kinds:u.new_agent(t)
                    u.connect((1,0),(2,0))
                    for p,q in es:u.connect(p,q)
                    if not polarized(u):continue
                    # Dedup the *whole native transition*, not only initial topology.
                    v=fork(u);rule=v.rewrite(1,2);h=(canon(u),canon(v))
                    if h in seen:continue
                    seen.add(h);assert polarized(v)
                    c[rule]+=1
    return dict(c)

if __name__=='__main__':
    import sys
    if sys.argv[1]=='small2':
        rows,c=small2();json.dump(dict(rows=rows,counts=c),open('g103_small2.json','w'));print(c);print(verify_polar_rules())
    else:
        from g096_closure import enumerate_small
        rows=[]
        for i,u in enumerate(enumerate_small(3)):
            r=find_polar_or_terminal(u.state(),depth=10,bound=18,limit=250);r.update(initial=u.state(),index=i);rows.append(r)
        json.dump(rows,open('g103_small3.json','w'),separators=(',',':'));print(Counter(r['status'] for r in rows),sum(r['counts']['expanded'] for r in rows))
