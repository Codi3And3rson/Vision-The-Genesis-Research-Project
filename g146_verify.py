"""Independent native replay and exhaustive local substitution fixtures."""
import json,itertools
from collections import Counter
from copy import deepcopy
from g146_birth import Observer
from g145_rendezvous import clone,wires,same,Universe,native
from g143_guard import discharge

def replay(r):
    u=clone(r['root']);base=clone(r['base']);ref=clone(r['initial_projection']);mods=r['modules'];unstarted={tuple(m['source']):m for m in mods};hp=set();labels={a:a for a in u.agents if a in base.agents};pending={tuple(q) for q in r['pending']};checks=0
    def project():
        v=clone(u);mp=labels.copy();h=hp.copy()
        for p,m in sorted(unstarted.items()):
            n=v.next_id;assert v.rewrite(*p)=='gamma-delta';mp.update(zip((n,n+1),m['target']));h.update(tuple(sorted((a,n+2+j))) for j,a in enumerate(m['helpers']))
        for q in sorted(h):assert v.rewrite(*q)=='gamma-gamma'
        assert set(mp)==set(v.agents) and {mp[a]:s for a,s in v.agents.items()}==base.agents
        assert {(mp[a],i):(mp[b],j) for (a,i),(b,j) in v.wires.items()}==base.wires
        assert same(native(base,pending)[0],ref)
    project()
    for q in r['trace']:
        q=tuple(q);n=u.next_id;rule=u.rewrite(*q)
        if q in unstarted:
            m=unstarted.pop(q);assert rule=='gamma-delta';labels.update(zip((n,n+1),m['target']));hp.update(tuple(sorted((a,n+2+j))) for j,a in enumerate(m['helpers']))
        elif q in hp:hp.remove(q);assert rule=='gamma-gamma'
        else:
            p=tuple(sorted(labels.pop(a) for a in q));m=base.next_id;assert base.rewrite(*p)==rule;labels.update(zip(range(n,u.next_id),range(m,base.next_id)))
            if p in pending:pending.remove(p)
            else:ref.next_id=m;assert ref.rewrite(*p)==rule
        project();assert len(u.agents)<=r['bound'];checks+=1
    assert not unstarted and not hp and not pending and same(u,clone(r['output']));return checks

def patterns(ports):
    if not ports:yield [];return
    a,*rest=ports
    for typ in ('free','external'):
        for tail in patterns(rest):yield [(a,typ)]+tail
    for b in rest:
        for tail in patterns([c for c in rest if c!=b]):yield [(a,b)]+tail

def local():
    stats=Counter()
    for pattern in patterns([(1,i) for i in range(3)]+[(2,i) for i in range(3)]):
        v=Universe(capacity=64,fuel=1000);assert [v.new_agent('delta') for _ in range(2)]==[1,2]
        for a,b in pattern:
            if b=='external':v.connect(a,(v.new_agent('epsilon'),0))
            elif b!='free':v.connect(a,b)
        o=Observer(v,[(1,2)]);o.check();o.step(next(iter(o.source_options())));o.check();stats['fixtures']+=1
        for order in itertools.permutations(o.helpers):
            x=deepcopy(o)
            for q in order:x.step(q);x.check();stats['helper_checks']+=1
            assert not x.special();stats['complete_orders']+=1
        # One ordinary target event may run before either helper or after exactly one helper.
        for prefix in [None,*sorted(o.helpers)]:
            x=deepcopy(o)
            if prefix:x.step(prefix);x.check()
            for q in set(x.u.active_pairs())-x.special():
                y=deepcopy(x);p=y.step(q);assert p is not None;y.check();stats['early_ordinary']+=1
                for h in sorted(y.helpers):y.step(h);y.check()
                assert not y.special()
    return dict(stats)

def transport_replay(r):
    u=clone(r['root']);n=u.next_id;assert u.rewrite(*r['pair'])=='gamma-delta';born=set(range(n,n+4));assert born==set(r['born']);assert all(u.wires[a,i][0] in born for a in born for i in (1,2));assert [(i,list(u.wires[n+i,0])) for i in r['slots']]==[(i,p) for i,p in r['touches']];v,k,_=discharge(u,set(r['guard_ids']));assert same(v,clone(r['projection_after'])) and k==r['guard_steps'];return len(r['slots'])

if __name__=='__main__':
    a=json.load(open('g146_birth.json'));b=json.load(open('g146_multi.json'));t=json.load(open('g146_transport.json'));l=local();print('local',l,flush=True);n=sum(replay(r) for r in a['rows']+b['rows']);m=sum(transport_replay(r) for r in t['rows']);z=dict(local=l,replay_checks=n,transport_checks=m,rows=len(a['rows'])+len(b['rows']));json.dump(z,open('g146_verify.json','w'),indent=2);print(z,flush=True)
