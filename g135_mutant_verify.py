"""Independent matching and native attainment for bounded rewiring descendants."""
import json,random,itertools
import numpy as np
from scipy.optimize import linear_sum_assignment
from g135_certify import instantiate
from g134_demo import reference,mapped
from g135_identity import clone
from g110_passive import passive
from g106_flow import canon,mixed_cycle

def run():
    rows=[];rng=random.Random(135006)
    for r in json.load(open('g135_mutants.json'))['rows']:
        assert r['status']=='bounded_period';u=clone(r['initial']);pos=0
        for p in r['prefix']:
            pos+=2*(u.agents[p[0]]!=u.agents[p[1]]);u.rewrite(*p)
        assert u.state()==r['entry'];n=len(r['trace']);w=[];v=clone(u)
        for p in r['trace']:w.append(2 if v.agents[p[0]]!=v.agents[p[1]] else -2);v.rewrite(*p)
        assert sum(w)==0 and mapped(u,v,{int(a):b for a,b in r['mapping'].items()});e={(a,b):d for a,b,d in r['phase_edges']};D=np.full((n,n),10**6,dtype=int);np.fill_diagonal(D,0)
        for (a,b),d in e.items():D[a,b]=min(D[a,b],d)
        for k in range(n):D=np.minimum(D,D[:,k,None]+D[None,k,:])
        negative=[i for i,x in enumerate(w) if x<0];positive=[i for i,x in enumerate(w) if x>0];cost=D[np.ix_(negative,positive)];a,b=linear_sum_assignment(cost);extra=int(2*cost[a,b].sum());assert extra==r['bound']['extra'] and int(cost[a,b].max())<10**6
        counts=r['bound']['counts'];assert all(counts[b]<=counts[a]+d for (a,b),d in e.items());assert sum(x*y for x,y in zip(w,counts))==extra
        c=r['bound'];bal=[0]*n;f=0
        for a,b,k,d in c['flow']:assert e[a,b]==d and k>0;bal[a]-=k;bal[b]+=k;f+=k*d
        assert bal==w and f==extra
        witness=dict(initial=r['entry'],trace=r['trace'],mapping=r['mapping']);s=dict(witness=witness,initial_population=len(u.agents));_,peak=reference(s,64);v,seq=instantiate(witness,counts);assert len(v.agents)==len(u.agents)+extra
        upper=len(r['initial']['agents'])+pos+extra;v=clone(r['initial']);observed=len(v.agents)
        for _ in range(4096):
            ps=v.active_pairs();assert ps;v.rewrite(*rng.choice(ps));observed=max(observed,len(v.agents));assert observed<=upper and not mixed_cycle(v)
        rows.append(dict(index=r['index'],period=n,entry_population=len(u.agents),entry_maximum=len(u.agents)+extra,entry_peak=peak,attainment_steps=len(seq),attainment_sequence=seq,root_upper_bound=upper,root_random_steps=4096,root_random_peak=observed,passive=len(r['passive']),prefix_steps=len(r['prefix']),matching_extra=extra));print(rows[-1],flush=True)
    return rows
if __name__=='__main__':json.dump({'rows':run()},open('g135_mutant_verify.json','w'))
