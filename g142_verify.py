"""Independent audit of acquisition outcomes, native witnesses, and sampling limits."""
import json,random,hashlib
from collections import Counter,defaultdict
from g142_acquire import acquire,outcomes,classify,extend
from g142_context import neighborhood
from g140_fingerprint import rotations
from g135_identity import clone,mixed_cycle
from g134_demo import mapped
from g141_demo import replay
from g136_cores import components
from genesis_kernel import Universe

def replay_blind(r):
    z=r.get('classification');u=clone(r['initial'])
    if z is None:return None
    for p in z.get('prefix',[]):u.rewrite(*p)
    if z['status']=='growth':
        assert mixed_cycle(u);n=len(u.agents)
        for p in z['pump']:u.rewrite(*p)
        assert len(u.agents)==n+16 and mixed_cycle(u)
        return dict(status='growth',prefix=len(z['prefix']),pump=len(z['pump']),increase=16)
    if z['status']=='bounded':
        v=clone(z['entry']);a=clone(v);assert set(v.active_pairs())<=set(map(tuple,z['trace']))
        for p in z['trace']:a.rewrite(*p)
        assert mapped(v,a,{int(x):y for x,y in z['mapping'].items()});return dict(status='period_replayed',period=len(z['trace']),passive=z['passive'])
    return dict(status=z['status'],prefix=len(z.get('prefix',[])))

def run():
    a=json.load(open('g142_acquire.json'));b=json.load(open('g142_context.json'));c=json.load(open('g142_pair.json'));rng=random.Random(142003);old={(r['parent'],r['trial']):r['witness'] for r in json.load(open('g140_reorder.json'))['rows']};cache={};label_checks=0;future_checks=0
    for r in a['fixed_rows']:
        if r['split']!='train':continue
        pid,_,t,j=r['key'].split(':');key=(pid,int(t));
        if key not in cache:cache[key]={k:w for k,w,_ in rotations(old[key])}
        w=cache[key][int(j)];u=clone(w['initial']);aa=list(acquire(u));m={x:i+1001 for x,i in zip(u.agents,rng.sample(range(len(u.agents)),len(u.agents)))};v=Universe(capacity=u.capacity,fuel=u.fuel);v.agents={m[x]:s for x,s in u.agents.items()};v.next_id=max(v.agents)+1
        for (x,i),(y,j) in u.wires.items():
            if (x,i)<(y,j):v.connect((m[x],i),(m[y],j))
        assert {(sig,tuple(m[x] for x in order)) for sig,order in aa}==set(acquire(v));label_checks+=len(aa)
        try:d=outcomes(w)
        except AssertionError:d=outcomes(extend(w))
        for q in r['rows']:
            order=tuple(q['order']);assert classify(order,d)[0]==q['outcome'];future_checks+=1
            for radius in (1,2,3,4):assert neighborhood(u,order,radius)==neighborhood(v,tuple(m[x] for x in order),radius)
    # Recalculate predictive performance with no parent-ID input to decoder.
    depth=[]
    for i in range(4):
        train=defaultdict(set)
        for r in b['records']:
            if r['split']=='train':train[r['hashes'][i]].add(r['outcome'])
        held=[r for r in b['records'] if r['split']=='holdout'];seen=[r for r in held if r['hashes'][i] in train];pure=[r for r in seen if len(train[r['hashes'][i]])==1];pos=[r for r in pure if next(iter(train[r['hashes'][i]])) in ('0123','0213','0312')]
        depth.append(dict(radius=i+1,holdout=len(held),seen=len(seen),unique_prediction=len(pure),correct=sum(r['outcome'] in train[r['hashes'][i]] for r in pure),positive_predictions=len(pos),positive_correct=sum(r['outcome'] in train[r['hashes'][i]] for r in pos)))
    native=[];positive=[]
    for rows in (b['blind'],c['rows']):
        for r in rows:
            z=replay_blind(r)
            if z:native.append(z)
    for rows in (b['realized'],c['realized']):
        for r in rows:positive.append(replay(r,512))
    # Locality: independent recurrent cores remain independent; free ports on surviving agents remain free.
    cores=json.load(open('g136_cores.json'))['rows'];checks=0;freechecks=0
    for core in cores:
        u=clone(core['core']['initial']);before=set(u.agents);w=Universe(capacity=512,fuel=100000);mp={x:w.new_agent(s) for x,s in u.agents.items()}
        for p,q in u.wires.items():
            if p<q:w.connect((mp[p[0]],p[1]),(mp[q[0]],q[1]))
        spare=w.new_agent('delta');a0=w.new_agent('gamma');a1=w.new_agent('delta');w.connect((a0,0),(a1,0));lineage={x:0 for x in mp.values()}|{spare:1,a0:2,a1:2}
        for _ in range(512):
            ps=w.active_pairs();assert ps;assert all(lineage[a]==lineage[b] for a,b in ps);p=rng.choice(ps);l=lineage[p[0]];surv=set(w.agents)-set(p);free={(x,i) for x in surv for i in range(3) if (x,i) not in w.wires};n=w.next_id;w.rewrite(*p)
            for x in p:del lineage[x]
            for x in range(n,w.next_id):lineage[x]=l
            assert all(lineage[x]==lineage[y] for (x,i),(y,j) in w.wires.items());assert not free.intersection(w.wires);assert spare in w.agents and all((spare,i) not in w.wires for i in range(3));checks+=1;freechecks+=len(free)
    return dict(relabel_candidate_checks=label_checks,future_outcome_rechecks=future_checks,predictive_audit=depth,blind_replays=native,positive_replays=positive,component_locality_steps=checks,surviving_free_port_checks=freechecks)
if __name__=='__main__':
    z=run();json.dump(z,open('g142_verify.json','w'),indent=2);print({k:v for k,v in z.items() if k not in ('blind_replays','positive_replays')})
