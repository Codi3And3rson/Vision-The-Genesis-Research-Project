"""Directed port-flow criterion for mixed-only nontermination.
All executions use the founding kernel. Same-sign edges are ignored only by
this observer, never removed from the executed graph.
"""
from collections import defaultdict,deque,Counter
from genesis_kernel import Universe
from g064_recurrence import canon
from g105_erasure import clone, mixed_pairs
from g103_polarity import sign

def directed(u):
    assert all(k in ('gamma','delta') for k in u.agents.values())
    out={a:[] for a in u.agents};inc={a:[] for a in u.agents}
    for p,q in u.wires.items():
        if sign(u.agents[p[0]],p[1])==1 and sign(u.agents[q[0]],q[1])==-1:
            out[p[0]].append((p,q));inc[q[0]].append((p,q))
    return out,inc

def mixed_cycle(u):
    out,_=directed(u)
    for p in mixed_pairs(u):
        g,d=sorted(p,key=lambda a:u.agents[a],reverse=True) # gamma > delta
        q=deque([d]);prev={d:None}
        while q and g not in prev:
            for edge in out[q.popleft()]:
                b=edge[1][0]
                if b not in prev:prev[b]=edge;q.append(b)
        if g in prev:
            path=[];a=g
            while a!=d:
                e=prev[a];path.append(e);a=e[0][0]
            return [((g,0),(d,0))]+path[::-1]
    return None

def cycle_check(u,c):
    assert len(c)>=2 and len({p[0] for p,q in c})==len(c)
    assert {u.agents[p[0]] for p,q in c}=={'gamma','delta'}
    for i,(p,q) in enumerate(c):
        assert u.wires[p]==q and q[0]==c[(i+1)%len(c)][0][0]
        assert sign(u.agents[p[0]],p[1])==1 and sign(u.agents[q[0]],q[1])==-1

def cycle_step(u,c):
    c=[(tuple(p),tuple(q)) for p,q in c];cycle_check(u,c)
    i=next(i for i,(p,q) in enumerate(c) if u.agents[p[0]]=='gamma' and u.agents[q[0]]=='delta')
    c=c[i:]+c[:i];g,d=c[0][0][0],c[0][1][0];a=c[-1][1][1];b=c[1][0][1];n=u.next_id
    assert a in (1,2) and b in (1,2)
    p=n+a-1;r=n+2+b-1
    mapping={(g,1):(n,0),(g,2):(n+1,0),(d,1):(n+2,0),(d,2):(n+3,0)}
    w=[((p,b),(r,a))]+[(mapping.get(x,x),mapping.get(y,y)) for x,y in c[1:]]
    assert u.rewrite(*sorted((g,d)))=='gamma-delta';cycle_check(u,w)
    return w,tuple(sorted((g,d)))

def inversion(u):
    """None iff a directed mixed cycle. Otherwise remove immutable monochrome
    cycles and count gamma-before-delta pairs along all finite boundary paths.
    Multiplicities of parallel directed edges retained, free ports counted.
    """
    if mixed_cycle(u):return None
    out,inc=directed(u);live=set(u.agents)
    # Find gamma cycles following their unique outgoing edge, delta cycles
    # following their unique incoming edge. All mixed SCCs already excluded.
    frozen=set()
    for a in u.agents:
        k=u.agents[a];path=[];seen={};b=a
        while b is not None and u.agents[b]==k and b not in frozen:
            if b in seen:frozen.update(path[seen[b]:]);break
            seen[b]=len(path);path.append(b)
            es=out[b] if k=='gamma' else inc[b]
            b=(es[0][1][0] if k=='gamma' else es[0][0][0]) if es else None
    live-=frozen
    suc={a:[q[0] for p,q in out[a] if q[0] in live] for a in live}
    pre={a:[p[0] for p,q in inc[a] if p[0] in live] for a in live}
    # Negative/positive ports missing from retained directed graph are sources/sinks.
    src={a:(2 if u.agents[a]=='gamma' else 1)-len(pre[a]) for a in live}
    sink={a:(1 if u.agents[a]=='gamma' else 2)-len(suc[a]) for a in live}
    deg={a:len(pre[a]) for a in live};q=deque(a for a in sorted(live) if deg[a]==0);order=[]
    while q:
        a=q.popleft();order.append(a)
        for b in suc[a]:
            deg[b]-=1
            if not deg[b]:q.append(b)
    assert len(order)==len(live)
    prefix={};gs={};suffix={}
    for a in order:
        prefix[a]=src[a]+sum(prefix[b] for b in pre[a])
        gs[a]=sum(gs[b]+(prefix[b] if u.agents[b]=='gamma' else 0) for b in pre[a])
    for a in reversed(order):suffix[a]=sink[a]+sum(suffix[b] for b in suc[a])
    return sum(gs[a]*suffix[a] for a in live if u.agents[a]=='delta')

def literal_inversion(u):
    """Independent path enumeration for acyclic directed graphs only."""
    out,inc=directed(u);count=0;paths=0
    def walk(a,g,v,seen):
        nonlocal count,paths
        if a in seen:raise ValueError('cycle')
        if u.agents[a]=='delta':v+=g
        else:g+=1
        end=(1 if u.agents[a]=='gamma' else 2)-len(out[a]);count+=end*v;paths+=end
        for _,q in out[a]:walk(q[0],g,v,seen|{a})
    for a in u.agents:
        for _ in range((2 if u.agents[a]=='gamma' else 1)-len(inc[a])):walk(a,0,0,set())
    return count,paths

def normalize(u,steps=512,pop=1024,check=True):
    v=clone(u,max(8192,pop+2));ps=[];start=inversion(v);last=start
    while True:
        cy=mixed_cycle(v)
        if cy:return dict(status='flow_growth',pairs=ps,terminal=v.state(),cycle=cy,inversion=start)
        pairs=mixed_pairs(v)
        if not pairs:return dict(status='mixed_normal',pairs=ps,terminal=v.state(),inversion=start)
        if len(ps)>=steps or len(v.agents)+2>pop:return dict(status='budget',pairs=ps,terminal=v.state(),inversion=start)
        p=pairs[0];assert v.rewrite(*p)=='gamma-delta';ps.append(p)
        if check:
            a=inversion(v);assert a is not None and a<last,(last,a);last=a
