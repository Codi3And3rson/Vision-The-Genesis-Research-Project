"""Independent native replay and small exhaustive controls for G-197."""
from g197_research import *
from g165_causal import Tagged


def replay(s,t):
    v=Universe.from_state(s)
    for p in t:v.rewrite(*p)
    return v


def causal_prefix(c,policy):
    # A tagged round embedding of the actual recorded parent split, under a
    # different order inside each full fair batch. Residual events are replayed
    # after the reference split to check exact equality, not just populations.
    reg={};r=Tagged(Universe.from_state(c['parent']),reg);events=[];batches=[];i=0
    for end in c['split_rounds']:
        ps=set(r.u.active_pairs());batch=[]
        for p in c['split_trace'][i:end]:
            assert tuple(p) in ps;batch.append(r.step(tuple(p)))
        i=end;batches.append(batch);events.extend(batch)
    assert canon(r.u)==canon(ready(c['split_state']))
    s=Tagged(Universe.from_state(c['parent']),reg);seen=set();order=[];rng=random.Random(197000+c['profile'])
    for batch in batches:
        ps=s.u.active_pairs();assert ps
        if policy=='reverse':ps.reverse()
        else:rng.shuffle(ps)
        for p in ps:
            e=s.step(p);assert e not in seen;seen.add(e);order.append(e)
        assert set(batch)<=seen
    assert set(events)<=seen
    for e in order:
        if e not in set(events):r.step_event(e)
    assert r.tagged_state()==s.tagged_state()
    return dict(policy=policy,rounds=len(batches),events=len(events),actual=len(order),residual=len(order)-len(events))


def brute(A,P,depth):
    # Independent unpruned exact BFS; no component factoring or species ledger.
    k=canon(A);target=canon(P);q=deque([(A.state(),0)]);seen={k};trials=0
    while q:
        s,d=q.popleft();v=Universe.from_state(s)
        if canon(v)==target:return d,trials
        if d==depth:continue
        for p in v.active_pairs():
            w=Universe.from_state(s);w.rewrite(*p);trials+=1;k=canon(w)
            if k not in seen:seen.add(k);q.append((w.state(),d+1))
    return None,trials


def controls():
    # Known recurrent targets and their connected inverse repair states.
    rows=[]
    for w in read('g064_results.json')['witnesses']:
        P=ready(w['initial']);v=ready(w['initial']);phase=[]
        for p in w['pairs']:
            phase.append(v.state());v.rewrite(*p)
        assert canon(v)==canon(P)
        inv,_=invert(P);src=[ready(s) for s,p,r in list(inv.values())[:3]]
        # Explicit native waste and nonempty quiescent components. The latter
        # cannot disappear and must not be incorrectly contracted.
        W=Universe(capacity=10000,fuel=1000000);a=W.new_agent('gamma');b=W.new_agent('gamma');W.connect((a,0),(b,0));W.connect((a,1),(b,1));W.connect((a,2),(b,2))
        Q=Universe(capacity=10000,fuel=1000000);a=Q.new_agent('gamma');b=Q.new_agent('gamma');Q.connect((a,0),(a,1));Q.connect((b,0),(b,1));Q.connect((a,2),(b,2));assert not Q.active_pairs()
        src.extend([join(P,W),join(src[0],W),join(P,Q),join(src[0],Q)])
        src.extend(ready(s) for s in phase[1:3])
        for A in src:
            for d in (1,3):
                exact,trials=brute(A,P,d);x,_=recover(A,P,d,20000,'component');assert x['status']!='capped';got=None if x['hit'] is None else len(x['hit']['trace']);assert got==exact,(got,exact)
                if got is not None:assert canon(replay(A.state(),x['hit']['trace']))==canon(P)
                rows.append(dict(initial=A.state(),target=P.state(),depth=d,shortest=exact,brute_trials=trials,pruned_trials=x['stats'].get('native_trials',0),status=x['status']))
    return rows


def audit(z,ext):
    st=Counter();rows=[];extra={x['profile']:x['search'] for x in ext['rows']}
    for r in z['rows']:
        c=r['case'];f=r['fair'];v=replay(c['parent'],c['split_trace']);assert v.state()==c['split_state'];st['split_steps']+=len(c['split_trace']);assert len(components(v))==2
        assert verify_sibling(c)==r['sibling'];st['sibling_steps']+=len(r['sibling']['trace'])
        # Check the certificate that the original persistent sibling cannot
        # vanish: either a nonempty normal form or a complete fair recurrence.
        b=c['sibling_certificate'];q=ready(b['screen']['initial']);q=replay(q.state(),b['screen']['trace']);assert q.state()==b['screen']['final']
        if b['recurrence']:
            rec=b['recurrence'];u=Universe.from_state(rec['initial']);root=canon(u);old=set(u.agents);assert canon(q)==root;start=0
            for end in rec['rounds']:
                assert [list(p) for p in u.active_pairs()]==rec['trace'][start:end]
                for p in rec['trace'][start:end]:u.rewrite(*p);assert len(components(u))==1;st['recurrence_steps']+=1
                start=end
            assert u.state()==rec['final'] and canon(u)==root and not old&set(u.agents)
        else:assert q.agents and not q.active_pairs()
        u=Universe.from_state(f['initial']);start=0;single=0
        for i,row in enumerate(f['rows'],1):
            ps=u.active_pairs();assert [list(p) for p in ps]==f['trace'][start:row['end']];rc=Counter();splits=0
            for p in ps:
                n=len(components(u));rc[u.rewrite(*p)]+=1;splits+=max(0,len(components(u))-n)
            cs=components(u);assert sorted(map(len,cs))==row['sizes'] and dict(rc)==row['rules'] and splits==row['splits'];start=row['end'];st['fair_steps']+=len(ps)
            if len(cs)==1:single=i
        assert u.state()==f['final'] and single==f['last_single'] and max(-1,single-len(c['split_rounds']))==f['excluded_through']
        au=[causal_prefix(c,p) for p in ('reverse','shuffle')];st['causal_controls']+=len(au);st['causal_steps']+=sum(x['actual'] for x in au)
        A,P=ready(c['A']),ready(c['parent']);x,best=recover(A,P,12,240,'component');assert x==r['search'][1];st['recovery_regenerated']+=1;st['recovery_trials']+=x['stats'].get('native_trials',0)
        if c['profile'] in extra:
            y,_=recover(A,P,12,2000,'component');assert y==extra[c['profile']];st['expanded_regenerated']+=1;st['recovery_trials']+=y['stats'].get('native_trials',0)
        closed=x['status']=='bounded_negative' or extra.get(c['profile'],{}).get('status')=='bounded_negative';assert closed or f['excluded_through']>=12
        rows.append(dict(profile=c['profile'],graph_closed=closed,causal_excluded_through=f['excluded_through'],causal_controls=au))
    c=controls();return dict(stats=dict(st),rows=rows,controls=c)

if __name__=='__main__':
    z=audit(read('g197_evidence.json'),read('g197_extended.json'));print(z['stats'],Counter(x['status'] for x in z['controls']),flush=True);open('g197_audit.json','w').write(json.dumps(z,separators=(',',':'))+'\n')
