"""Standard-library replay of the recurrent two-sheet cover of reduced core 264."""
import json,random
from pathlib import Path
from g134_demo import reference,mapped
from genesis_kernel import Universe
from g147_cover import gauge,sweep,setup
ROOT=Path(__file__).resolve().parent

def load():
    return next(r for r in json.loads((ROOT/'g147_recur.json').read_text())['rows'] if r['id']=='264' and r['voltage_period']==2)

def certify(r,which):
    w=r['weights'];w=w if which=='max' else [-v for v in w];n=len(w);e={(a,b):d for a,b,d in r['phase_edges']};z=r[which+'_cert'];c=z['counts'];D=[[0 if i==j else e.get((i,j),10**6) for j in range(n)] for i in range(n)]
    for k in range(n):
        for i in range(n):
            for j in range(n):D[i][j]=min(D[i][j],D[i][k]+D[k][j])
    assert max(map(max,D))<10**6;assert all(c[b]-c[a]<=d for (a,b),d in e.items());pairs=z['matching'];assert sorted(a for a,b,d in pairs)==[i for i,x in enumerate(w) if x<0];assert sorted(b for a,b,d in pairs)==[i for i,x in enumerate(w) if x>0];assert all(D[a][b]==d for a,b,d in pairs);assert 2*sum(d for a,b,d in pairs)==sum(x*y for x,y in zip(w,c))==z['extra']
    return z['extra']

def attain(r,which,events):
    u=Universe.from_state(r['witness']['initial']);live={('initial',a):a for a in u.agents};seq=r[which+'_sequence']
    for k,j in seq:
        a,b=events[k,j];p=tuple(sorted((live.pop(a),live.pop(b))));assert p in u.active_pairs();n=u.next_id;u.rewrite(*p)
        for i,v in enumerate(range(n,u.next_id)):live['birth',k,j,i]=v
    return len(u.agents)

def main():
    r=load();u=Universe.from_state(r['witness']['initial']);s=dict(witness=r['witness'],initial_population=len(u.agents));assert len(u.agents)+certify(r,'max')==r['maximum'];assert len(u.agents)-certify(r,'min')==r['minimum'];events,peak=reference(s,64);assert attain(r,'max',events)==r['maximum'];assert attain(r,'min',events)==r['minimum'];rng=random.Random(147);pmax=len(u.agents);pmin=pmax;original=set(u.agents);turnover=None
    for i in range(4096):
        opts=u.active_pairs();assert opts;u.rewrite(*rng.choice(opts));pmax=max(pmax,len(u.agents));pmin=min(pmin,len(u.agents));assert r['minimum']<=len(u.agents)<=r['maximum']
        if turnover is None and not original.intersection(u.agents):turnover=i+1
    core=next(c['core'] for c in json.loads((ROOT/'g136_cores.json').read_text())['rows'] if c['id']=='264');b,tr,m=setup(core);x=r['voltage'];vs=[x]
    for _ in range(2):x=gauge(b,sweep(b,tr,m,x)[0])[0];vs.append(x)
    assert vs[0]==vs[-1]!=vs[1] and all(vs)
    print(json.dumps(dict(parent='264',initial=r['initial'],period=r['phase_count'],voltage_orbit=vs,minimum=r['minimum'],maximum=r['maximum'],attained_minimum=attain(r,'min',events),attained_maximum=attain(r,'max',events),reference_periods=64,reference_peak=peak,random_steps=4096,random_minimum=pmin,random_peak=pmax,initial_agents_all_consumed_at=turnover),indent=2))
if __name__=='__main__':main()
