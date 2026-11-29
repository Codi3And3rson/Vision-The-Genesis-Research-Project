"""Exhaustive short native trace comparison against causal ideals."""
from g169_ideal import *

def short_audit(root,q):
    h,blocked=quota_wave(root,q);idx={e['pair']:i for i,e in enumerate(h.events)};raw=set();schedules=collections.Counter();stats=collections.Counter()
    def brute(u,ids,mask,c):
        raw.add(mask);schedules[mask.bit_count()]+=1
        for p in u.active_pairs():
            r=rule_of(u,p)
            if c[r]==q[r]:continue
            i=idx[tuple(sorted(ids[a] for a in p))];e=h.events[i];assert not (mask>>i&1) and e['closure']&~mask==1<<i
            v=clone(u);n=v.next_id;assert v.rewrite(*p)==RULES[r];nt=ids.copy();nt.update(zip(range(n,v.next_id),e['born']));m=mask|1<<i
            # Compare every reachable labelled state with the canonical ideal replay.
            w,_,wid=h.replay(root,m);inv={a:b for b,a in wid.items()};
            assert sorted((nt[a],s) for a,s in v.agents.items())==sorted((inv[a],s) for a,s in w.agents.items())
            assert sorted((nt[a],i0,nt[b],j) for (a,i0),(b,j) in v.wires.items())==sorted((inv[a],i0,inv[b],j) for (a,i0),(b,j) in w.wires.items())
            stats['native_trials']+=1;brute(v,nt,m,inc(c,r))
    brute(clone(root),{a:a for a in root.agents},0,(0,0,0))
    ideals={0};queue=[0]
    while queue:
        m=queue.pop();c=h.counts(m)
        for i,e in enumerate(h.events):
            if m>>i&1 or c[e['rule']]==q[e['rule']] or e['closure']&~m!=1<<i:continue
            n=m|1<<i
            if n not in ideals:ideals.add(n);queue.append(n)
    assert raw==ideals
    # Independent necessary-cover audit: enumerate all ideals and verify every possible
    # successful original motif cover contains a cover enumerated by the targeted solver.
    for B in (0,1,2):
        s,_,complete=covers(h,q,B);assert complete
        assert all(m in ideals and sum(not m&x for x in h.hits)<=B for m in s)
        for m in ideals:
            if sum(not m&x for x in h.hits)<=B:assert any(x&m==x for x in s)
            else:assert not any(x&m==x for x in s)
    return dict(q=q,events=len(h.events),rounds=len(h.ends),blocked=blocked,schedules=dict(schedules),native_trials=stats['native_trials'],ideals=len(ideals),cover_audits=3)

def run():
    rng=random.Random(169001);states,_=phase_states();roots=[(f'phase:{i}',clone(states[i])) for i in (9,21,26,41,42)]+[(f'random:{i}',random_root(rng,2+2*(i%4))) for i in range(20)];rows=[]
    for label,u in roots:
        q=(2,1,1);z=short_audit(u,q);z.update(label=label,root=u.state());rows.append(z)
    for r in load('g168_repair.json')['rows']:
        u=clone(r['remainder']);z=short_audit(u,(1,1,1));z.update(label=r['label'],root=u.state());rows.append(z);print(r['label'],z['native_trials'],z['ideals'],flush=True)
    save('g169_audit.json',dict(rows=rows));print('audit',len(rows),sum(r['native_trials'] for r in rows),sum(r['ideals'] for r in rows),flush=True)
if __name__=='__main__':run()
