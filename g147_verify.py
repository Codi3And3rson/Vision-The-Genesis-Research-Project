"""Exhaustive stable-class sweeps and independent lifted bound/lineage checks."""
import json,random
from collections import Counter
from g147_cover import *
from g147_recur import orbits,witness
from g147_strands import columns
from g123_routing import fixed_transducer
from g119_period import phase_graph
from g135_identity import State
from g135_certify import instantiate
from g136_cores import components

def audit():
    cores=json.load(open('g136_cores.json'))['rows'];data=json.load(open('g147_cover.json'))['rows'];rr=json.load(open('g147_recur.json'))['rows'];out=[];check=[]
    for r,c in zip(data,cores):
        base,tr,m=setup(c['core']);cs,n=columns(c['core']);assert cs==r['columns'];s=Counter();nonzero=0
        for o in orbits(r):
            for x in o:
                y,cross,rec=sweep(base,tr,m,x,True);assert gauge(base,y)[0]==xor_map(cs,x);assert bool(x)==(len(components(clone(rec[0])))==1);assert bool(x)==(len(components(rec[2]))==1);s['native_sweeps']+=1;s['native_steps']+=2*len(tr);nonzero+=bool(x)
        # Random arbitrary (including transient) voltage vectors; quotient reaches stable image.
        rng=random.Random(147123);stable={x for o in orbits(r) for x in o};settle=Counter()
        for _ in range(64):
            x=gauge(base,rng.getrandbits(r['wires']))[0];k=0
            while x not in stable:
                x=xor_map(cs,x);k+=1;assert k<=len(r['ranks'])-1
            settle[k]+=1
        out.append(dict(id=r['id'],**s,nonzero=nonzero,transient_samples=dict(settle),strand_checks=n));print(out[-1],flush=True)
    for r in rr:
        c=next(c for c in cores if c['id']==r['id']);base,tr,m=setup(c['core']);T=len(tr);g=phase_graph(fixed_transducer(base,tr,m));es=list(g.edges(data='lag'));weights=fixed_transducer(base,tr,m)['weights'];u=clone(r['witness']['initial']);w=r['witness'];assert r['minimum']==2*c['minimum'] and r['maximum']==2*c['maximum'];ev,_=reference(dict(witness=w,initial_population=len(u.agents)),128);lookup={frozenset(p):e for e,p in ev.items()};s=State(u);counts=[0]*T;rng=random.Random(147900+len(check));checks=0;original=set(u.agents);old_lives=[]
        for j in range(1024):
            ps=s.active();assert ps and all(p in lookup for p in ps);p=rng.choice(list(ps));e=lookup[p];s.step(ps[p],e);counts[(e[1]//2)%T]+=1
            assert all(counts[b]-counts[a]<=2*d for a,b,d in es);checks+=len(es);assert r['minimum']<=len(s.u.agents)<=r['maximum'];assert len(s.u.agents)==r['initial']+sum(w*n for w,n in zip(weights,counts))
            if not original.intersection(s.u.agents) and not old_lives:old_lives.append(j+1)
        # Causal completion back to exact period after arbitrary reordered prefix.
        K=max(k for k,j in s.done)+1;complete=0
        for e,p in ev.items():
            if e[0]<K and e not in s.done:s.step(s.active()[frozenset(p)],e);complete+=1
        # Compare via expected event-labelled reference state at K periods.
        v=State(u)
        for e,p in ev.items():
            if e[0]<K:v.step(v.active()[frozenset(p)],e)
        assert s.graph()==v.graph();assert not original.intersection(s.u.agents);assert old_lives
        check.append(dict(id=r['id'],voltage_period=r['voltage_period'],random_steps=1024,aggregated_inequalities=checks,initial_agents_all_consumed_at=old_lives[0],completion_steps=complete,completed_periods=K));print(check[-1],flush=True)
    return dict(stable=out,asynchronous=check)
if __name__=='__main__':json.dump(audit(),open('g147_verify.json','w'),indent=2)
