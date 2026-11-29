"""Bipolar epsilon cycles and odd minimal connected initial representatives."""
from g104_odd import *
from g103_equivalence import inverse_epsilon
from g064_recurrence import native_step

def signs(u):
    e={}
    for p,q in edges(u):
        a,b=u.agents[p[0]],u.agents[q[0]]
        if a==b=='epsilon':e[p[0]]=1;e[q[0]]=-1
        elif a=='epsilon':e[p[0]]=-sign(b,q[1])
        elif b=='epsilon':e[q[0]]=-sign(a,p[1])
    for a,k in u.agents.items():
        if k=='epsilon':e.setdefault(a,1)
    return e

def verify_signed(u,e):
    assert set(e)=={a for a,k in u.agents.items() if k=='epsilon'}
    def s(p):return e[p[0]] if p[0] in e else sign(u.agents[p[0]],p[1])
    assert all(s(p)==-s(q) for p,q in edges(u))
    c=Counter(u.agents.values());assert c['delta']-c['gamma']+sum(e.values())==sum(s((a,p)) for a,k in u.agents.items() for p in range(ARITY[k]+1) if (a,p) not in u.wires)
    return [c['gamma'],c['delta'],sum(x==1 for x in e.values()),sum(x==-1 for x in e.values())]

def signed_step(u,e,p):
    old=dict(u.agents);n=u.next_id;rule=u.rewrite(*p)
    for a in p:e.pop(a,None)
    if rule in ('gamma-epsilon','delta-epsilon'):
        typ=rule.split('-')[0]
        for a in range(n,u.next_id):e[a]=sign(typ,1)
    return rule,verify_signed(u,e)

def run():
    cycles=[];odd=[];seen=set()
    for s,ps,group,index in cycle_sources():
        u=fresh(s)
        if list(u.agents.values()).count('epsilon')!=2:continue
        e=signs(u);initial_counts=verify_signed(u,e);trace=[];v=fork(u)
        for p in ps:
            rule,c=signed_step(v,e,p);trace.append(dict(pair=p,rule=rule,counts=c))
        assert canon(v)==canon(u) and verify_signed(v,e)==initial_counts
        assert Counter(x['rule'] for x in trace)=={'gamma-delta':1,'gamma-epsilon':1,'delta-epsilon':1,'epsilon-epsilon':1}
        cert=screen(u);assert cert;replay_cert(u,cert,4)
        cycles.append(dict(group=group,index=index,initial=s,initial_counts=initial_counts,trace=trace,terminal=v.state(),growth=cert))
        # Append an isolated free epsilon only during synthesis. Reverse one native
        # erasure involving that epsilon and an existing attached epsilon. The
        # resulting initial graph is connected. Its actual native erasure splits it.
        target=fork(u);free=target.new_agent('epsilon')
        for pred,p,rule in inverse_epsilon(target,False):
            if len(rooted(pred,min(pred.agents))[1])!=5:continue
            k=canon(pred)
            if k in seen:continue
            seen.add(k);w=fork(pred);assert w.rewrite(*p)==rule and canon(w)==canon(target)
            # Native continuation replay: the original four-agent IDs can change
            # under inverse erasure; use a port-preserving map on the surviving core.
            parts=components(w);core=next(a for a in parts if len(a.agents)==4);m=mapping(u,core);assert m
            templ=fork(u);tail=[]
            for pair in ps:
                q=tuple(sorted(m[a] for a in pair));n0=templ.next_id;n1=w.next_id
                assert templ.rewrite(*pair)==w.rewrite(*q)
                m.update(zip(range(n0,templ.next_id),range(n1,w.next_id)));tail.append(q)
            assert canon(w)==canon(target)
            odd.append(dict(group=group,index=index,initial=pred.state(),prefix=[p],boundary=target.state(),cycle=tail,terminal=w.state()))
    return dict(bipolar_cycles=cycles,connected_initial_odd=odd,counts=dict(bipolar=len(cycles),connected_initial=len(odd)))
if __name__=='__main__':
    r=run();write('g104_epsilon_polar.json',r);print(r['counts'])
