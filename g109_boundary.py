"""Boundary algebra on binary mixed-normal states. Analytical graph cuts are not native rewrites."""
from collections import Counter,deque
from g108_paths import profile,direct
from g107_cycles import splice
from g106_flow import directed,mixed_cycle,clone,mixed_pairs
from g107_frozen import frozen,project
from g104_defects import defect
from g103_polarity import sign
from g064_recurrence import canon


def dag_counts(u):
    out,inc=directed(u);deg={a:len(es) for a,es in inc.items()};q=deque(a for a in sorted(deg) if not deg[a]);order=[]
    while q:
        a=q.popleft();order.append(a)
        for _,p in out[a]:
            b=p[0];deg[b]-=1
            if not deg[b]:q.append(b)
    if len(order)!=len(u.agents):return None
    pre={};down={}
    for a in order:pre[a]=(1 if u.agents[a]=='delta' else 2)-len(inc[a])+sum(pre[p[0]] for p,_ in inc[a])
    for a in reversed(order):down[a]=int(u.agents[a]=='delta')+sum(down[p[0]] for _,p in out[a])
    return pre,down,sum(pre[a]-1 for a in order if u.agents[a]=='delta')


def predict(u,pair):
    assert not mixed_pairs(u) and not mixed_cycle(u)
    wires=splice(u,pair);v=project(u,set(pair));add=[]
    for x,y in wires:
        a,b=sign(v.agents[x[0]],x[1]),sign(v.agents[y[0]],y[1])
        if a==b:v.connect(x,y)
        else:add.append((x,y) if a==1 else (y,x))
    # Frozen cycles are irrelevant to costs; keep them in graph to detect new cycles.
    terms=[];base=profile(v)[0]['steps'];assert base==0
    for idx,(x,y) in enumerate(add):
        f,_=frozen(v);w=project(v,f);counts=dag_counts(w);assert counts is not None
        if x[0] in f or y[0] in f:term=0
        else:
            pre,down,_=counts;term=(pre[x[0]]-1)*down[y[0]]
        v.connect(x,y)
        if mixed_cycle(v):
            for a,b in add[idx+1:]:v.connect(a,b)
            return dict(status='flow_growth',new_edges=add,terms=terms,terminal=v.state())
        cost=profile(v)[0]['steps'];assert cost==base+term,(u.state(),pair,x,y,base,term,cost)
        terms.append(term);base=cost
    n0=len(u.agents);x0=sum(defect(u)[0]);x1=sum(defect(v)[0]);j=len(mixed_pairs(v))
    assert x1-x0<=1-2*j,(u.state(),pair,j,x0,x1)
    assert (base>0)==(j>0)
    return dict(status='finite',cost=base,new_edges=add,terms=terms,delta_defects=x1-x0,mixed_pairs=j,delta_population=2*(base-1),delta_potential=2*(base-1+x1-x0),terminal=v.state())


def verify(u,p,execute=True):
    r=predict(u,p);v=clone(u);v.rewrite(*p);w=clone(r['terminal']);assert v.agents==w.agents and v.wires==w.wires
    if r['status']=='flow_growth':assert mixed_cycle(v);return r
    assert profile(v)[0]['steps']==r['cost']
    if execute:
        from g106_flow import normalize
        z=normalize(v,steps=r['cost']+1,pop=8192,check=False);assert z['status']=='mixed_normal' and len(z['pairs'])==r['cost']
        assert len(clone(z['terminal']).agents)-len(u.agents)==r['delta_population']
        r['normal']=z['terminal'];r['pairs']=z['pairs']
    return r


def two_wire_formula(u,pair):
    """Closed-form cross term for two new directed edges on an entirely acyclic successor."""
    v=project(u,set(pair));add=[]
    for x,y in splice(u,pair):
        a,b=sign(v.agents[x[0]],x[1]),sign(v.agents[y[0]],y[1])
        if a!=b:add.append((x,y) if a==1 else (y,x))
    if len(add)!=2:return None
    r=dag_counts(v)
    if r is None:return None
    w=clone(v)
    for x,y in add:w.connect(x,y)
    if dag_counts(w) is None:return None
    pre,down,base=r;out,_=directed(v)
    def paths(a,b):
        if a==b:return 1
        memo={}
        def visit(c):
            if c==b:return 1
            if c not in memo:memo[c]=sum(visit(q[0]) for _,q in out[c])
            return memo[c]
        return visit(a)
    (x,y),(z,t)=add;x,y,z,t=(p[0] for p in (x,y,z,t))
    a,b=pre[x]-1,pre[z]-1;d,e=down[y],down[t]
    p,q=paths(y,z),paths(t,x);assert not(p and q)
    individual=[a*d,b*e];cross=a*p*e+b*q*d
    assert dag_counts(w)[2]==base+sum(individual)+cross
    return dict(individual=individual,cross=cross,paths=[p,q],cost=base+sum(individual)+cross)


def boundary_matrix(u):
    """Integer path matrix on negative/positive boundary ports of a directed DAG.
    Boundary ports include defects and free ports, not just free ports.
    Parallel paths and distinct indexed ports are retained.
    """
    if dag_counts(u) is None:return None
    out,inc=directed(u);sources=[];sinks=[]
    for a,k in u.agents.items():
        sources.extend((a,i) for i in range(3) if sign(k,i)==-1 and all(q!=(a,i) for _,q in inc[a]))
        sinks.extend((a,i) for i in range(3) if sign(k,i)==1 and all(p!=(a,i) for p,_ in out[a]))
    sources.sort();sinks.sort();by_agent={a:[] for a in u.agents}
    for t in sinks:by_agent[t[0]].append(t)
    memo={}
    def row(a):
        if a not in memo:
            c=Counter(by_agent[a])
            for _,q in out[a]:c.update(row(q[0]))
            memo[a]=c
        return memo[a]
    return {(s,t):row(s[0])[t] for s in sources for t in sinks},sources,sinks


def matrix_plug(matrix,x,y):
    """Plug positive output x to negative input y; None iff creates a cycle."""
    B,S,T=matrix;assert x in T and y in S
    if B[y,x]:return None
    S=[s for s in S if s!=y];T=[t for t in T if t!=x]
    return {(s,t):B[s,t]+B[s,x]*B[y,t] for s in S for t in T},S,T


def matrix_audit(u,p,r):
    v=project(u,set(p));B=boundary_matrix(v)
    if B is None:return None
    # Same-sign splice wires have no effect on directed path matrix.
    cycle=False;updates=0;entries=0
    for x,y in r['new_edges']:
        B=matrix_plug(B,x,y);v.connect(x,y);actual=boundary_matrix(v);updates+=1
        assert B==actual
        if B is None:cycle=True;break
        entries+=len(B[0])
    formula=two_wire_formula(u,p)
    if formula is not None:assert r['status']=='finite' and formula['cost']==r['cost']
    return dict(updates=updates,entries=entries,cycle=cycle,cross=formula['cross'] if formula else 0,two_formula=bool(formula))
