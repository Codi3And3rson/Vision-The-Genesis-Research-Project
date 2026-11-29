"""Standard-library native replay and inverse-bound demonstration."""
import json
from pathlib import Path
from genesis_kernel import Universe
from g064_recurrence import verify_mapping
from g157_older import older
from g157_inverse import check
from g156_skeleton import build,solve
from g156_alt import alt_solve
from collections import Counter
R=Path(__file__).resolve().parent
def load(n):return json.loads((R/n).read_text())
def demo():
    d=Universe.from_state(next(r['min_state'] for r in load('g136_cores.json')['rows'] if r['id']=='264'));data=load('g157_264.json')['rows'][0];assert all(check(d,[{int(j):a for j,a in g.items()} for g in p],12,Counter()) for p in data['examples']);out=[]
    for n in (0,2,4,6,8,10,12):
        r=next(x for x in load('g157_precursor.json')['rows'] if x['old']==n);u=Universe.from_state(r['root']);initial=set(u.agents);peak=len(initial)
        for p in r['trace']:u.rewrite(*p);peak=max(peak,len(u.agents))
        assert u.state()==r['final'] and len(initial&set(u.agents))==n;assert verify_mapping(d,u,{int(a):b for a,b in r['mapping'].items()})
        for p in r['continuation']:u.rewrite(*p);assert 12<=len(u.agents)<=52
        out.append(dict(older=n,newborn=12-n,initial=len(initial),construction_steps=len(r['trace']),peak=peak,continuation_steps=len(r['continuation'])))
    q=load('g157_directed.json')['examples']['contradiction_principal'];st,ev,m,o=build(q['order'],{s:list(map(tuple,a)) for s,a in q['assign'].items()});dm={int(a):o[tuple(z)] for a,z in q['daughter_slots'].items()};z=solve(st,ev,m,dm,d);assert z==q['result'];assert alt_solve(st,ev,m,dm,d)==z['status']
    return dict(target='264',previous_partitions=data['prior_admissible'],admitted_partitions=data['stats']['admitted'],relaxed_older_bounds=[older(d,m) for m in (8,10,12)],replayed_precursors=out,representative_productive_skeleton=z['status'],productive_emitter_found=False)
if __name__=='__main__':print(json.dumps(demo(),indent=2))
