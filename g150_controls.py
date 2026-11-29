"""Independent product controls and exact common-boundary checks."""
import json,itertools,random
from pathlib import Path
from g143_guard import product,clone,components
from g134_demo import mapped,reference
from g150_compartment import audit
from g135_identity import canon,State

def load(f):return json.loads(Path(f).read_text())
def combine(a,b):
    u,groups=product(clone(a['initial']),clone(b['initial']));initial=u.state();tr=[];mapping={}
    for c,group in zip((a,b),groups):
        template=clone(c['initial']);ids=dict(zip(sorted(template.agents),sorted(group)));start=ids.copy()
        for p in c['trace']:
            q=tuple(sorted(ids[x] for x in p));n=u.next_id;k=template.next_id;u.rewrite(*q);template.rewrite(*p);ids.update(zip(range(k,template.next_id),range(n,u.next_id)));tr.append(q)
        mapping.update({start[int(x)]:ids[y] for x,y in c['mapping'].items()})
    assert mapped(clone(initial),u,mapping);return dict(initial=initial,trace=tr,mapping=mapping)
def run():
    cs=load('g136_cores.json')['rows'];out=[]
    for a,b in itertools.combinations_with_replacement(cs,2):
        w=combine(a['core'],b['core']);z=audit(w);assert z['gain']==0 and z['scc']==2 and z['components']==2 and z['cross_births']==z['cross_causal_edges']==0 and not z['wire_dead'];z['pair']=[a['id'],b['id']];out.append(z)
        # Freeze the entire first compartment while the other executes 16 full periods.
        s=State(w['initial']);events,_=reference(dict(witness=w,initial_population=len(s.u.agents)),16);T=len(a['core']['trace']);original=set(s.u.agents);groups=components(s.u);A=next(g for g in groups if set(w['trace'][0])<=g);snapshot={x:y for x,y in s.u.wires.items() if x[0] in A};steps=0;peak=len(s.u.agents)
        for e,p in events.items():
            if e[1]<T:continue
            s.step(s.active()[frozenset(p)],e);steps+=1;assert A<=set(s.u.agents) and snapshot=={x:y for x,y in s.u.wires.items() if x[0] in A};peak=max(peak,len(s.u.agents));assert peak<=len(A)+b['maximum']
        z['independent_steps']=steps;z['peak']=peak;z['frozen_agents']=len(A)
    Path('g150_controls.json').write_text(json.dumps(dict(rows=out),indent=2)+'\n');print('controls',len(out),sum(r['independent_steps'] for r in out),flush=True)

def match_release():
    core=next(c for c in load('g136_cores.json')['rows'] if c['id']=='264');u=clone(core['core']['initial']);paths={canon(u):[]};tr=[]
    for q in core['core']['trace']:
        u.rewrite(*q);tr.append(q);paths.setdefault(canon(u),tr.copy())
    # Independently reachable known core frontiers; record path from exact reference root.
    u=clone(core['core']['initial']);rng=random.Random(150264);tr=[]
    for _ in range(512):
        q=rng.choice(u.active_pairs());u.rewrite(*q);tr.append(q);paths.setdefault(canon(u),tr.copy())
    out=[]
    for r in load('g150_release.json')['rows']:
        w=r['receiver_certificate']['witness'];u=clone(w['initial']);rng=random.Random(r['seed']);tr=[];found=None
        for _ in range(513):
            k=canon(u)
            if k in paths:found=dict(known_trace=paths[k],receiver_trace=tr.copy(),matched_population=len(u.agents));break
            q=rng.choice(u.active_pairs());u.rewrite(*q);tr.append(q)
        out.append(dict(seed=r['seed'],match=found))
    Path('g150_identity.json').write_text(json.dumps(dict(rows=out,known_frontiers=len(paths)),indent=2)+'\n');print('identity',sum(r['match'] is not None for r in out),len(out),flush=True)
if __name__=='__main__':run()
