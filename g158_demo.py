"""Portable replay of seven donor compositions, bypass, and rejected skeleton."""
from g158_inverse import *
from g143_guard import same
from g158_bypass import verify_case
from g158_donation import bounds

def demo():
    rows=load('g158_donation.json')['rows'];out=[]
    for k in (0,2,4,6,8,10,12):
        r=next(r for r in rows if r['parent']=='264' and r['old']==k and r['guard_kind']=='direct_delta');u=clone(r['root']);initial=set(u.agents)
        for p in r['trace']:u.rewrite(*p);assert len(u.agents)<=r['bound']
        assert u.state()==r['final'] and len(components(u))==2 and set(u.agents)&initial==set(r['donor_ids'])
        for c in r['continuation']:
            v=sub(u,set(c['ids']))
            for p in c['trace']:v.rewrite(*p);assert 12<=len(v.agents)<=52
            assert same(v,clone(c['final']))
        out.append(dict(older=k,root=len(initial),parent=len(r['parent_ids']),daughter=len(r['daughter_ids']),construction_steps=len(r['trace']),old_edges_initial=r['initial_old_edges'],old_edges_final=r['final_old_edges'],initial_donor_cut=r['initial_cut'],peak=r['peak'],bound=r['bound'],continuation_steps=256))
        if k==12:b=verify_case(r);b={x:b[x] for x in ('small_initial','root_initial','small_final','checks')}
    q=load('g158_bridge.json')['examples']['reject_wire'];st,ev,m,o,old=donor_build(q['order'],{s:list(map(tuple,a)) for s,a in q['assign'].items()},list(map(tuple,q['donor_slots'])));dm={int(a):o[tuple(s)] for a,s in q['slots'].items()};seed={}
    for x,y in q['seed']:put(seed,tuple(x),tuple(y))
    d=clone(next(r['min_state'] for r in load('g136_cores.json')['rows'] if r['id']=='264'));z=solve_bi(st,ev,m,dm,d,seed=seed);assert z==q['result']
    return dict(constructive_controls=out,all_older_bypass=b,minimum_event_donor_bounds=bounds(),representative_skeleton=z['status'],returning_emitter_found=False)
if __name__=='__main__':print(json.dumps(demo(),indent=2))
