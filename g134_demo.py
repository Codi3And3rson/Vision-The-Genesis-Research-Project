"""Standard-library reproduction of the G-134 primary witness.
No solver, third-party dependency, or kernel modification is required.
"""
import argparse,json,random
from pathlib import Path
from genesis_kernel import Universe
ROOT=Path(__file__).resolve().parent

def load():return json.loads((ROOT/'g134_seed.json').read_text())
def mapped(a,b,m):
    return set(m)==set(a.agents) and set(m.values())==set(b.agents) and all(a.agents[i]==b.agents[j] for i,j in m.items()) and {((m[i],p),(m[j],q)) for (i,p),(j,q) in a.wires.items()}==set(b.wires.items())
def validate_bound(s):
    e={(a,b):d for a,b,d in s['phase_edges']};w=[2]*8+[-2]*8;z=s['bound'];c=z['counts'];assert all(d>=0 and (d>0 or a<b) for (a,b),d in e.items());assert min(c)>=0 and all(c[b]<=c[a]+d for (a,b),d in e.items());balance=[0]*16;cost=0
    for a,b,f,d in z['flow']:
        assert e[a,b]==d and f>0;balance[a]-=f;balance[b]+=f;cost+=f*d
    assert balance==w and cost==sum(x*y for x,y in zip(w,c))==z['extra'];assert s['initial_population']+cost==s['maximum_population']
    for root in range(16):
        seen={root}
        for _ in range(16):seen|={b for a,b in e if a in seen}
        assert len(seen)==16
    return cost

def reference(s,periods):
    c=s['witness'];start=Universe.from_state(c['initial']);u=Universe.from_state(c['initial']);template=Universe.from_state(c['initial']);mp={int(a):b for a,b in c['mapping'].items()};maps={a:a for a in start.agents};token={a:('initial',a) for a in start.agents};events={};peak=len(u.agents)
    births=[]
    for p in c['trace']:
        n=template.next_id;template.rewrite(*p);births.append(list(range(n,template.next_id)))
    for k in range(periods):
        for j,p in enumerate(c['trace']):
            x,y=sorted(maps[a] for a in p);assert (x,y) in u.active_pairs();events[k,j]=[token[x],token[y]];n=u.next_id;u.rewrite(x,y);del token[x],token[y];
            for i,a in enumerate(births[j]):maps[a]=n+i;token[n+i]=('birth',k,j,i)
            peak=max(peak,len(u.agents))
        maps={a:maps[b] for a,b in mp.items()};assert mapped(start,u,maps);assert len(u.agents)==s['initial_population']
    assert set(start.active_pairs())<=set(map(tuple,c['trace']))
    return events,peak

def attain(s,events):
    u=Universe.from_state(s['witness']['initial']);live={('initial',a):a for a in u.agents};peak=len(u.agents)
    for k,j in s['attainment_sequence']:
        a,b=events[k,j];x,y=live.pop(a),live.pop(b);n=u.next_id;u.rewrite(*sorted((x,y)))
        for i,v in enumerate(range(n,u.next_id)):live['birth',k,j,i]=v
        peak=max(peak,len(u.agents))
    assert peak==len(u.agents)==s['maximum_population'];return peak

def main():
    p=argparse.ArgumentParser();p.add_argument('--periods',type=int,default=64);p.add_argument('--random-steps',type=int,default=10000);a=p.parse_args();assert 1<=a.periods<=60000 and 0<=a.random_steps<=1000000;s=load();validate_bound(s);e,peak=reference(s,max(a.periods,max(k for k,j in s['attainment_sequence'])+1));attained=attain(s,e);u=Universe.from_state(s['witness']['initial']);rng=random.Random(134)
    random_peak=len(u.agents)
    for _ in range(a.random_steps):
        ps=u.active_pairs();assert ps;u.rewrite(*rng.choice(ps));random_peak=max(random_peak,len(u.agents));assert random_peak<=s['maximum_population']
    print(json.dumps(dict(periods=max(a.periods,max(k for k,j in s['attainment_sequence'])+1),reference_peak=peak,proven_maximum=s['maximum_population'],attained_maximum=attained,random_steps=a.random_steps,random_peak=random_peak),indent=2))
if __name__=='__main__':main()
