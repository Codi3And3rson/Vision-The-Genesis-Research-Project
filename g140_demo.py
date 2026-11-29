"""Standard-library replay of stored phase-invariant support and signal certificates."""
import json,random
from pathlib import Path
from genesis_kernel import Universe
from g134_demo import reference
ROOT=Path(__file__).resolve().parent


def weighted_value(u,d):
    assert set(u.agents.values())<= {'gamma','delta'}
    return sum(d[0] if x=='gamma' else d[1] for x in u.agents.values())


def check_support(r):
    w=r['weights'];z=r['certificate'];c=z['counts'];n=len(w);E=r['edges'];D=[[0 if a==b else 10**6 for b in range(n)] for a in range(n)]
    for a,b,d in E:D[a][b]=min(D[a][b],d);assert c[b]-c[a]<=d
    for k in range(n):
        for i in range(n):
            for j in range(n):D[i][j]=min(D[i][j],D[i][k]+D[k][j])
    bal=[0]*n;cost=0
    for a,b,d,f in z['matching']:
        assert d==D[a][b] and f>0 and c[b]-c[a]==d;bal[a]-=f;bal[b]+=f;cost+=d*f
    assert bal==w and cost==z['extra']==sum(a*b for a,b in zip(w,c))
    cert=r['witness'];u=Universe.from_state(cert['initial']);base=weighted_value(u,r['direction']);events,_=reference({'witness':cert,'initial_population':len(u.agents)},max(c)+1);live={('initial',a):a for a in u.agents};steps=0
    for (k,j),(a,b) in events.items():
        if k>=c[j]:continue
        x,y=live.pop(a),live.pop(b);m=u.next_id;u.rewrite(*sorted((x,y)))
        for i,v in enumerate(range(m,u.next_id)):live['birth',k,j,i]=v
        steps+=1
    assert weighted_value(u,r['direction'])==base+cost==r['maximum'];return dict(parent=r['parent'],direction=r['direction'],maximum=r['maximum'],attainment_steps=steps,gamma=sum(s=='gamma' for s in u.agents.values()),delta=sum(s=='delta' for s in u.agents.values()))


def signal(r):
    u=Universe.from_state(r['initial']);pops=[len(u.agents)]
    for q in r['sequence']:u.rewrite(*q);pops.append(len(u.agents))
    assert u.state()==r['output'] and pops==r['populations'];p=Universe.from_state(r['parent_after']);m={int(k):v for k,v in r['parent_mapping'].items()};group={m[k] for k in p.agents};assert {k:u.agents[k] for k in group}=={m[k]:v for k,v in p.agents.items()};assert {a:b for a,b in u.wires.items() if a[0] in group}=={(m[a],i):(m[b],j) for (a,i),(b,j) in p.wires.items()}
    assert r['output_symbol']==('gamma' if r['symbols'].count('gamma')%2 else 'delta');rng=random.Random(140);peak=len(u.agents);membership={k:int(k in group) for k in u.agents};cnt=[0,0]
    for _ in range(2048):
        ps=u.active_pairs();assert ps;q=rng.choice(ps);g=membership[q[0]];assert membership[q[1]]==g;n=u.next_id;u.rewrite(*q)
        for a in q:del membership[a]
        for a in range(n,u.next_id):membership[a]=g
        cnt[g]+=1;assert all(membership[a[0]]==membership[b[0]] for a,b in u.wires.items());peak=max(peak,len(u.agents));assert peak<=r['output_bound']
    return dict(parent=r['parent'],signals=r['symbols'],output=r['output_symbol'],construction_steps=len(r['sequence']),daughter_ceiling=r['daughter_ceiling'],root_upper_bound=r['root_upper_bound'],random_peak=peak,random_steps=sum(cnt),parent_steps=cnt[1])


def run():
    d=json.loads((ROOT/'g140_seed.json').read_text());return dict(fingerprints=[check_support(r) for r in d['fingerprints']],signals=[signal(r) for r in d['signals']])
if __name__=='__main__':print(json.dumps(run(),indent=2))
