"""Replay all observed branch histories, separation and predecessor certificates."""
from g168_repair import *
from g168_factor import audit

def norm(x):return json.loads(json.dumps(x))
def branch_replay(r,z,known):
    ob=Observer(known);u,live,hist,splits=prefix(r,ob);queue=[(local(u,s),p,hist[p]) for p,s in sorted(live.items())];assert norm(splits)==z['prefix_splits'] and len(queue)==z['initial_branches']
    for i,s in enumerate(z['segments']):
        v,p,h=queue.pop(0);assert v.state()==s['root'] and list(p)==s['path'];x,cs=segment(v,p,h,ob,i);assert norm(x)==s;queue.extend(cs)
    assert norm([p for _,p,_ in queue])==z['unexplored_paths'];assert dict(ob.stats)==z['stats'] and norm(ob.hits)==z['certified_hits'] and norm(ob.matches)==z['ancestral_matches']

def repair_replay(r,known,full=False):
    P=clone(r['root']);u=clone(P);u.capacity=10000;u.fuel=1000000
    for p in r['split_trace']:
        old=clone(u);u.rewrite(*p)
    assert u.state()==r['split_state'] and len(components(old))==1
    D,R=[local(u,s) for s in sorted(components(u),key=len)];assert D.state()==r['daughter'] and R.state()==r['remainder']
    a,b=p;sp=old.agents[a];assert sp==old.agents[b]
    e=(old.wires[a,1],old.wires[b,2 if sp=='gamma' else 1]);f=(old.wires[a,2],old.wires[b,1 if sp=='gamma' else 2])
    v,q=inverse_ann(u,sp,e,f);assert canon(v)==canon(old);v.rewrite(*q);assert v.agents==u.agents and v.wires==u.wires
    assert len(blocks(R))-len(blocks(P))==14 and len(blocks(R))==r['remainder_motifs'];assert r['split_defect']==1
    w=clone(D)
    for p in r['daughter_trace']:w.rewrite(*p)
    assert w.state()==r['daughter_final'] and canon(w) in known and len(components(w))==1
    assert norm(bridge_counts(P,D))==r['bridge']
    for t in r['repair']:
        q=quota(R,P,t['K']);assert list(q)==t['quota'] and sum(q)==t['length']
        if t['K']==0:assert len(blocks(R))+q[0]-2*sum(q)>len(blocks(P)) and t['complete']
        if t['witness']:
            v=clone(R)
            for p in t['witness']:v.rewrite(*p)
            assert mapping(P,v)
        if full:assert norm(repair(R,P,t['K'],t['cap']))==t

def demo(full=False):
    z=load('g168_branches.json');r=load('g168_repair.json');f=load('g168_factor.json');known=certified();sel=selected();assert len(sel)==len(z['rows'])==len(r['rows'])==len(f['rows'])==6
    for x,b,t,h in zip(sel,z['rows'],r['rows'],f['rows']):
        assert x['label']==b['label']==t['label']==h['label'];branch_replay(x,b,known);repair_replay(t,known,full);assert norm(audit(x))==h
    ss=[s for x in z['rows'] for s in x['segments']];rep=[t for x in r['rows'] for t in x['repair']];tot=collections.Counter();bridges=collections.Counter()
    for t in rep:tot.update(t['stats'])
    for x in r['rows']:bridges.update(x['bridge']['counts'])
    return dict(candidates=6,prefix_events=sum(x['stats']['prefix_events'] for x in z['rows']),local_segments=len(ss),local_events=sum(len(s['trace']) for s in ss),local_rounds=sum(s['rounds'] for s in ss),stops=dict(collections.Counter(s['stop'] for s in ss)),exact_event_topology_checks=sum(x['stats']['exact_checks'] for x in z['rows']),over_canonical_cap=sum(x['stats']['over_canonical_cap'] for x in z['rows']),certified_lineages=sum(len(x['certified_hits']) for x in z['rows']),ancestral_matches=sum(len(x['ancestral_matches']) for x in z['rows']),daughter_entry_events=sum(len(x['daughter_trace']) for x in r['rows']),factorization=dict(cases=len(f['rows']),branch_orders=2*len(f['rows']),projected_events=sum(x['events'] for x in f['rows']),stitched_events=2*sum(x['events'] for x in f['rows'])),repair=dict(cases=len(rep),closed_negative=sum(t['complete'] and not t['witness'] for t in rep),capped=sum(not t['complete'] for t in rep),stats=dict(tot),search_regenerated=full,returns=sum(bool(t['witness']) for t in rep)),last_split_descriptions=dict(bridges),last_split_total=sum(bridges.values()),bridge_sample_replays=sum(len(x['bridge']['examples']) for x in r['rows']),exact_reproduction=False)
if __name__=='__main__':
    import sys
    print(json.dumps(demo('--full' in sys.argv),indent=2))
