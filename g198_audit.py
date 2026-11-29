"""Independent quota coverage controls and reverse-batch native replay."""
from g198_research import *

def audit_frontier(f):
    reg={};r=Tagged(Universe.from_state(f['initial']),reg);ev=[tuple(e) for e in f['events']];idx={e:i for i,e in enumerate(ev)};assert len(idx)==len(ev)
    q=f['quota'];rules=[]
    for i,p in enumerate(f['trace']):
        rules.append(kind(r.u,p));assert r.step(tuple(p))==ev[i]
    assert r.u.state()==f['final']
    assert [sum(1<<i for i,x in enumerate(rules) if x==k) for k in range(3)]==[int(x,16) for x in f['rule_masks']]
    # Reverse the order inside each original batch. Use sets of event indices,
    # rather than the production bitmask code, to verify birth prerequisites.
    s=Tagged(Universe.from_state(f['initial']),reg);birth={tag:set() for tag in s.tags.values()};pos=0
    def cone(p):
        e=s.event(p);d=birth[e[0]]|birth[e[1]];c=[sum(rules[j]==k for j in d) for k in range(3)];c[kind(s.u,p)]+=1;return e,d,c
    for end in f['rounds']:
        eligible={cone(p)[0] for p in s.u.active_pairs() if fits(cone(p)[2],q)};assert eligible==set(ev[pos:end])
        for e in reversed(ev[pos:end]):
            inv={b:a for a,b in s.tags.items()};p=tuple(sorted(inv[x] for x in e));assert p in s.u.active_pairs();ee,d,c=cone(p);i=idx[e];assert ee==e and sum(1<<j for j in d)==int(f['deps'][i],16) and fits(c,q)
            n=s.u.next_id;s.step_event(e)
            for a in range(n,s.u.next_id):birth[s.tags[a]]=d|{i}
        pos=end
    assert pos==len(ev) and s.tagged_state()==r.tagged_state()
    blocked=[]
    for p in s.u.active_pairs():
        e,d,c=cone(p);blocked.append((e,tuple(c),fits(c,q)))
    assert sorted(blocked)==sorted((tuple(x['event']),tuple(x['counts']),x['eligible']) for x in f['blocked'])
    if f['status']=='saturated':assert not any(x[2] for x in blocked)
    return len(ev)

def brute_quota(A,P,L):
    # Native enumeration with exact rule counts and canonical topology, no
    # causal ancestry, quota propagation, or inventory lower bounds.
    k=canon(A);target=canon(P);q=deque([(A.state(),(0,0,0))]);seen={(k,(0,0,0))};hits=set();trials=0
    while q:
        s,c=q.popleft();u=Universe.from_state(s)
        if canon(u)==target:hits.add(c)
        if sum(c)==L:continue
        for p in u.active_pairs():
            v=Universe.from_state(s);k=kind(v,p);v.rewrite(*p);trials+=1;cc=list(c);cc[k]+=1;cc=tuple(cc);key=(canon(v),cc)
            if key not in seen:seen.add(key);q.append((v.state(),cc))
    return hits,trials,len(seen)

def controls():
    inputs=[(r['initial'],r['target'],r['depth']) for r in read('g197_audit.json')['controls']]
    # Add reachable targets from varied native schedules and their phase roots.
    rng=random.Random(198005)
    for r in read('g197_evidence.json')['rows'][::2]:
        A=ready(r['case']['A']);v=ready(A.state())
        for i in range(5):
            ps=v.active_pairs()
            if not ps:break
            v.rewrite(*rng.choice(ps))
        inputs.append((A.state(),v.state(),5))
    out=[]
    for a,b,L in inputs:
        A,P=ready(a),ready(b);hits,trials,n=brute_quota(A,P,L);rs=solve(A,P,L,3000,3000,3000);got=set();steps=0
        for r in rs:
            f=r['frontier'];steps+=audit_frontier(f);assert r['status']!='capped';q=tuple(f['quota'])
            if r['status']=='hit':
                got.add(q);u=Universe.from_state(f['initial'])
                for p in r['cut']['hit']['trace']:u.rewrite(*p)
                assert canon(u)==canon(P)
        assert got==hits,(got,hits);out.append(dict(initial=a,target=b,depth=L,quotas=len(rs),hits=sorted(hits),brute_trials=trials,brute_states=n,frontier_steps=steps))
    return out

def audit():
    st=Counter();out=[]
    for name in ('g198_recovery.json','g198_deep.json'):
        for r in read(name)['rows']:
            for y in r['rows']:
                f=y['frontier'];st['frontiers']+=1;st['native_replay_steps']+=2*audit_frontier(f)
                if y['propagation'] is not None:assert propagate(f)==y['propagation'];st['propagation_checks']+=1
        print(name,dict(st),flush=True)
    c=controls();print('controls',len(c),'quota checks',sum(x['quotas'] for x in c),'hits',sum(len(x['hits']) for x in c),'brute trials',sum(x['brute_trials'] for x in c),flush=True)
    return dict(stats=dict(st),controls=c)
if __name__=='__main__':
    z=audit();open('g198_audit.json','w').write(json.dumps(z,separators=(',',':'))+'\n')
