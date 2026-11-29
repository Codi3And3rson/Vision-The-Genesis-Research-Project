"""Potential-priority native exploration, followed by event-identity return."""
from g161_search import *
import heapq

def explore(cap=8000, expansions=2500):
    r=load('g136_cores.json')['rows'][2];u=clone(r['min_state']);u.capacity=10000;u.fuel=1000000
    k=canon(u);seen={k:(u.state(),None,None,0)};queue=[(phi(u),len(u.agents),0,0,k)];stats=collections.Counter();hist=collections.Counter()
    while queue and stats['expanded']<expansions:
        pot,n,dep,_,k=heapq.heappop(queue);v=clone(seen[k][0]);stats['expanded']+=1;hist[pot]+=1
        assert r['minimum']<=n<=r['maximum'] and v.active_pairs()
        for pair in v.active_pairs():
            w=clone(v);w.rewrite(*pair);stats['edges']+=1;z=canon(w)
            if z in seen:stats['known_edges']+=1;continue
            if len(seen)>=cap:stats['omitted_edges']+=1;continue
            seen[z]=(w.state(),k,pair,dep+1);heapq.heappush(queue,(phi(w),len(w.agents),dep+1,len(seen),z))
    best=min(seen,key=lambda k:(phi(clone(seen[k][0])),len(seen[k][0]['agents']),seen[k][3]))
    state=seen[best][0];tr=[];k=best
    while seen[k][1] is not None:
        _,j,p,_=seen[k];tr.append(p);k=j
    return dict(states=len(seen),frontier=len(queue),stats=dict(stats),expanded_hist=dict(hist),complete=not queue and not stats['omitted_edges'],cap=cap,expansion_limit=expansions,witness=dict(state=state,trace=tr[::-1],phi=phi(clone(state))))

def certificate(witness):
    # Standard-library event identity observer, based on the actual inherited
    # reference trace (avoid inherited optional imports).
    r=load('g136_cores.json')['rows'][2];w=r['core'];u=clone(w['initial']);template=clone(u);mp={int(a):b for a,b in w['mapping'].items()};ids={a:a for a in u.agents};tok={a:('initial',a) for a in u.agents};birth=[];ev={}
    for p in w['trace']:
        n=template.next_id;template.rewrite(*p);birth.append(list(range(n,template.next_id)))
    for k in range(256):
        for j,p in enumerate(w['trace']):
            x,y=sorted(ids[a] for a in p);ev[k,j]=frozenset((tok[x],tok[y]));n=u.next_id;u.rewrite(x,y);del tok[x],tok[y]
            for i,a in enumerate(birth[j]):ids[a]=n+i;tok[n+i]=('birth',k,j,i)
        ids={a:ids[b] for a,b in mp.items()}
    lookup={p:e for e,p in ev.items()};u=clone(w['initial']);tok={a:('initial',a) for a in u.agents};done=set();trace=[]
    def step(p,e):
        assert frozenset(tok[x] for x in p)==ev[e] and e not in done;n=u.next_id;u.rewrite(*p)
        for a in p:del tok[a]
        for i,a in enumerate(range(n,u.next_id)):tok[a]=('birth',*e,i)
        done.add(e);trace.append(list(p))
    def active():return {frozenset(tok[x] for x in p):p for p in u.active_pairs()}
    for k,j in r['min_sequence']:step(active()[ev[k,j]],(k,j))
    assert u.agents==clone(r['min_state']).agents and u.wires==clone(r['min_state']).wires;min_length=len(trace)
    z=witness;phase_trace=z['trace']
    for p in phase_trace:step(tuple(p),lookup[frozenset(tok[a] for a in p)])
    assert u.agents==clone(z['state']).agents and u.wires==clone(z['state']).wires;phase=u.state();phase_end=len(trace);K=max(e[0] for e in done)+1
    for e,p in ev.items():
        if e[0]>=K:break
        if e not in done:step(active()[p],e)
    assert mapping(clone(w['initial']),u);assert len(done)==K*len(w['trace'])
    return dict(root=w['initial'],trace=trace,min_length=min_length,phase_end=phase_end,phase=phase,return_state=u.state(),return_periods=K,phi=phi(clone(phase)),completion_length=len(trace)-phase_end)

if __name__=="__main__":
    z=explore();z["certificate"]=certificate(z["witness"]);save("g162_phase.json",z);print(z["states"],z["stats"],z["witness"]["phi"],len(z["witness"]["trace"]),z["certificate"]["return_periods"],flush=True)
