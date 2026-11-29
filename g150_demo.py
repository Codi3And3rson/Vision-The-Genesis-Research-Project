"""Standalone standard-library replay of selective release and native guard pulses."""
import json,random
from pathlib import Path
from genesis_kernel import Universe
from g143_guard import clone,components,same
from g064_recurrence import canon
from g134_demo import mapped
ROOT=Path(__file__).resolve().parent

def load(f):return json.loads((ROOT/f).read_text())
def sub(u,ids):
    v=clone(u);v.agents={a:s for a,s in u.agents.items() if a in ids};v.wires={a:b for a,b in u.wires.items() if a[0] in ids and b[0] in ids};v.validate();return v

def replay(r,ident,core):
    u=clone(r['root']);taps=set(map(tuple,r['taps']));relays=set(map(tuple,r['relay_pairs']));start=r['detached_at'];end=start+r['renewal_steps'];rec=set(r['receiver_ids']);frozen=clone(r['frozen']);peak=len(u.agents);checks=0;turn=None
    for i,p in enumerate(r['trace']):
        q=tuple(p);n=u.next_id;assert q in u.active_pairs()
        if i<end:assert q not in taps|relays
        if start<=i<end:assert set(q)<=rec
        u.rewrite(*q);peak=max(peak,len(u.agents));assert peak<=r['bound']
        if i+1==start:assert rec in components(u) and same(sub(u,rec),clone(r['receiver']))
        if start<=i<end:
            rec.difference_update(q);rec.update(range(n,u.next_id));assert same(sub(u,set(u.agents)-rec),frozen);assert 12<=len(rec)<=52;checks+=1
            if turn is None and not rec&set(r['receiver_ids']):turn=i+1-start
        if i+1==end:assert same(sub(u,rec),clone(r['receiver_before_release']))
        if end<=i<end+6:assert q in taps|relays and same(sub(u,rec),clone(r['receiver_before_release']))
    assert turn==r['receiver_turnover'] and same(u,clone(r['output'])) and peak==r['peak']
    c=r['receiver_certificate'];v=clone(r['receiver']);
    for q in c['prefix']:v.rewrite(*q)
    w=c['witness'];assert same(v,clone(w['initial']));a=clone(v)
    for q in w['trace']:v.rewrite(*q)
    assert mapped(a,v,{int(x):y for x,y in w['mapping'].items()})
    m=ident['match'];assert m is not None;b=clone(core['core']['initial']);v=clone(w['initial'])
    for q in m['known_trace']:b.rewrite(*q)
    for q in m['receiver_trace']:v.rewrite(*q)
    assert canon(b)==canon(v) and len(v.agents)==m['matched_population']
    return dict(parent=r['parent'],branch=r['branch'],detached_at=start,independent_steps=checks,initial_receiver_agents_consumed_at=turn,receiver_minimum=12,receiver_maximum=52,release_steps=6,observed_peak=peak,prepared_bound=r['bound'],common_boundary_population=len(v.agents),exact_replay=True)

def guard_replay(r):
    u=clone(r['root']);ids=set(r['guard_ids']);peak=len(u.agents);guard_steps=0
    for i,q in enumerate(r['trace']):
        n=u.next_id;assert q in [list(x) for x in u.active_pairs()];u.rewrite(*q)
        if set(q)<=ids:ids.difference_update(q);ids.update(range(n,u.next_id));guard_steps+=1
        else:assert not set(q)&ids
        peak=max(peak,len(u.agents));assert peak<=r['bound']
    assert not ids and guard_steps==4*r['depth'] and same(u,clone(r['output'])) and peak==r['peak'];return dict(depth=r['depth'],native_steps=len(r['trace']),guard_steps=guard_steps,detached_at=r['detached_at'],first_tap=r['first_tap'],completed_at=r['completed_at'],detached_before_tap=r['detached_before_tap'],peak=peak,bound=r['bound'])

def main():
    core=next(c for c in load('g136_cores.json')['rows'] if c['id']=='264');r=next(r for r in load('g150_release.json')['rows'] if r['seed']==150018);ident=next(x for x in load('g150_identity.json')['rows'] if x['seed']==r['seed']);g=next(x for x in load('g150_guarded.json')['rows'] if x['parent']=='264' and x['depth']==12 and x['detached_before_tap']);print(json.dumps(dict(selective_release=replay(r,ident,core),native_guard=guard_replay(g)),indent=2))
if __name__=='__main__':main()
