"""Exact native quotient closure with explicit overflow/growth rejection.
Canonical keys discard only agent IDs and host counters. No runtime graph editing.
"""
from collections import Counter,deque
from itertools import product
from genesis_kernel import Universe, ARITY
from g064_recurrence import canon, rooted, matchings, native_step
from g095_cycle_growth import directed_cycle


def enumerate_small(n):
    """All connected mixed-active nets, all symbols and partial matchings."""
    seen=set(); raw=0
    for tail in product(('gamma','delta','epsilon'),repeat=n-2):
        kinds=('gamma','delta')+tail
        ports=[(a,p) for a,k in enumerate(kinds,1) for p in range(ARITY[k]+1) if (a,p) not in ((1,0),(2,0))]
        for es in matchings(ports,True):
            u=Universe(capacity=64,fuel=100000)
            for k in kinds:u.new_agent(k)
            u.connect((1,0),(2,0))
            for a,b in es:u.connect(a,b)
            if len(rooted(u,1)[1])!=n:continue
            k=canon(u)
            if k in seen:continue
            seen.add(k);yield u


def audit(initial,bound=24,limit=1500,cache=None,trace=False):
    """DFS all native choices, unless a counterexample or search budget occurs.
    Cache stores only sound negative reachability certificates for this bound.
    A cached witness is a chain of exact canonical successor keys, not ID-specific pairs.
    """
    if cache is None:cache={}
    u=Universe.from_state(initial);u.capacity=bound+2;u.fuel=1000000
    root=canon(u);states={root:u.state()};edges={};parents={root:None};todo=[root];cnt=Counter();peak=len(u.agents)
    def reject(k,reason,tail=None):
        # All ancestors along this one discovered path inherit the same rejection.
        if tail is None:cache[k]=(reason,None)
        else:cache[k]=(reason,tail)
        t=k
        while parents[t] is not None:
            prev,p=parents[t];cache[prev]=(reason,t);t=prev
        out=dict(status=reason,states=len(states),expanded=len(edges),peak=peak,**cnt)
        if trace:
            v=Universe.from_state(states[root]);log=[];cur=root
            while cache[cur][1] is not None:
                target=cache[cur][1]
                for p in v.active_pairs():
                    w=Universe.from_state(v.state());w.rewrite(*p)
                    if canon(w)==target:break
                else:raise AssertionError('cached edge not reproducible')
                log.append(native_step(v,p));cur=target
            out.update(trace=log,terminal=v.state())
            assert (reason=='growth' and directed_cycle(v)) or (reason=='overflow' and len(v.agents)>bound) or (reason=='quiescent' and not v.active_pairs())
        return out
    while todo:
        k=todo.pop();v=Universe.from_state(states[k]);ps=v.active_pairs()
        if k in cache:
            cnt['cache_hits']+=1
            reason,tail=cache[k];return reject(k,reason,tail)
        if len(edges)>=limit:return dict(status='node_bound',states=len(states),expanded=len(edges),peak=peak,**cnt)
        if directed_cycle(v):return reject(k,'growth')
        if not ps:return reject(k,'quiescent')
        row=[]
        for p in sorted(ps,key=lambda p: ({v.agents[x] for x in p}=={'gamma','delta'},p)):
            w=Universe.from_state(v.state());w.rewrite(*p);cnt['transitions']+=1;peak=max(peak,len(w.agents));h=canon(w)
            if len(w.agents)>bound:
                cache[h]=('overflow',None);return reject(k,'overflow',h)
            row.append(h)
            if h not in states:
                states[h]=w.state();parents[h]=(k,p);todo.append(h)
        edges[k]=row
    # Every transition was actually taken; no omitted capacity-blocked edges.
    rev={k:[] for k in states}
    for k,row in edges.items():
        for h in row:rev[h].append(k)
    back={root};todo=[root]
    while todo:
        for k in rev[todo.pop()]:
            if k not in back:back.add(k);todo.append(k)
    return dict(status='closed_recurrent' if len(back)==len(states) else 'closed_nonquiescent',states=len(states),expanded=len(edges),returnable=len(back),peak=peak,**cnt)
