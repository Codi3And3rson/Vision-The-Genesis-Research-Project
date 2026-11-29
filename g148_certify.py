"""Exact scaled extrema, independent native recurrence and asynchronous count checks."""
import json,random
from g148_cover import clone,setup,canonical,lift,monodromy
from g134_demo import reference,mapped
from g135_identity import State
from g123_routing import fixed_transducer
from g119_period import phase_graph
from g136_cores import components

def eventkey(k,j,s,T,d,K):return k//K,((k%K)*T+j)*d+s

def replay_sequence(root,events,seq,T,d,K):
    s=State(root)
    for k,j in seq:
        for a in range(d):
            e=eventkey(k,j,a,T,d,K);p=frozenset(events[e]);assert p in s.active();s.step(s.active()[p],e)
    return len(s.u.agents),len(s.done)

def certify(r,c,seed):
    d,K=r['degree'],r['period'];b,tr,m=setup(c['core']);T=len(tr);w=r['witness'];u=clone(w['initial']);N=len(u.agents);assert len(w['trace'])==d*K*T and len(components(u))==1
    assert N==d*c['initial'];v=clone(u)
    for p in w['trace']:v.rewrite(*p)
    assert mapped(u,v,{int(a):z for a,z in w['mapping'].items()})
    nperiod=max(20,512//(d*K*T)+10, max(k for k,j in c['max_sequence']+c['min_sequence'])//K+2)
    ev,_=reference(dict(witness=w,initial_population=N),nperiod);lookup={frozenset(p):e for e,p in ev.items()};assert len(lookup)==len(ev)
    lo,ls=replay_sequence(u,ev,c['min_sequence'],T,d,K);hi,hs=replay_sequence(u,ev,c['max_sequence'],T,d,K);assert (lo,hi)==(d*c['minimum'],d*c['maximum'])
    trans=fixed_transducer(b,tr,m);g=phase_graph(trans);edges=list(g.edges(data='lag'));weights=trans['weights'];counts=[0]*T;s=State(u);rng=random.Random(seed);checks=0;peak=N;minimum=N;original=set(u.agents);turn=None;opts=0;compcounts={}
    for i in range(512):
        ps=s.active();assert ps and all(p in lookup for p in ps);opts+=len(ps);p=rng.choice(list(ps));e=lookup[p];s.step(ps[p],e);counts[(e[1]//d)%T]+=1
        assert all(counts[b]-counts[a]<=d*lag for a,b,lag in edges);checks+=len(edges);n=len(s.u.agents);assert n==N+sum(w*k for w,k in zip(weights,counts)) and lo<=n<=hi;peak=max(peak,n);minimum=min(minimum,n)
        if turn is None and not original.intersection(s.u.agents):turn=i+1
        cc=len(components(s.u));compcounts[str(cc)]=compcounts.get(str(cc),0)+1
    end=max(k for k,j in s.done)+1;pending=0
    for e,p in ev.items():
        if e[0]<end and e not in s.done:s.step(s.active()[frozenset(p)],e);pending+=1
    ref=State(u)
    for e,p in ev.items():
        if e[0]<end:ref.step(ref.active()[frozenset(p)],e)
    assert s.graph()==ref.graph()
    return dict(id=r['id'],degree=d,mode=r['mode'],group=r['group'],deck=r['deck'],orbit_period=K,native_period=len(w['trace']),initial=N,minimum=lo,maximum=hi,attainment_steps=ls+hs,random_steps=512,random_peak=peak,random_minimum=minimum,aggregate_checks=checks,enabled_options=opts,turnover=turn,component_counts=compcounts,completion_steps=pending)

def main():
    cs={c['id']:c for c in json.load(open('g136_cores.json'))['rows']};rs=json.load(open('g148_cover.json'))['representatives'];out=[]
    for r in rs:
        z=certify(r,cs[r['id']],14800+len(out));out.append(z);print(z,flush=True);json.dump(dict(rows=out),open('g148_certify.json','w'),indent=2)
if __name__=='__main__':main()
