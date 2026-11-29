"""Residual transport for the unrestricted mathematical rewrite relation.
If S -> T and S ->* U, then T ->* V with U=V or U -> V (up to IDs).
Each residual step changes population by at most two. This proves unbounded
reachable population is forward invariant, without fixing a scheduler.
"""
from g102_screen import *

def iso(a,b):
    """Exact symbol/index isomorphism including disconnected components."""
    def components(u):
        unseen=set(u.agents);out=[]
        while unseen:
            _,ids=rooted(u,min(unseen));unseen.difference_update(ids)
            code,order=min((rooted(u,x) for x in ids),key=lambda t:t[0]);out.append((code,order))
        return sorted(out,key=lambda t:t[0])
    x,y=components(a),components(b)
    assert [c for c,_ in x]==[c for c,_ in y]
    m={i:j for (_,p),(_,q) in zip(x,y) for i,j in zip(p,q)}
    assert verify_mapping(a,b,m);return m

def transport(s,other,seq):
    a=fresh(s);b=fork(a);q=tuple(sorted(other));assert q in a.active_pairs();b.rewrite(*q);c=Counter();log=[]
    for p in seq:
        p=tuple(sorted(p));assert p in a.active_pairs()
        if q is not None and p==q:
            a.rewrite(*p);assert canon(a)==canon(b);q=None;c['absorbed']+=1
        else:
            probe=fork(a)
            if q is not None:
                assert q in probe.active_pairs() and not set(p)&set(q);probe.rewrite(*q);c['diamonds']+=1
            m=iso(probe,b);bp=tuple(sorted(m[x] for x in p));assert bp in b.active_pairs();b.rewrite(*bp);log.append(bp);a.rewrite(*p)
            check=fork(a)
            if q is not None:assert q in check.active_pairs();check.rewrite(*q)
            assert canon(check)==canon(b)
        assert abs(len(a.agents)-len(b.agents))<=2
        c['original_steps']+=1
    return dict(original_end=a.state(),alternative_end=b.state(),alternative_prefix=[other]+log,residual=q,counts=dict(c),difference=len(b.agents)-len(a.agents))

def concrete_growth(u,w,rounds=8):
    v=fresh(u.state());ps=[]
    if w['type']=='cycle':
        cy=w['cycle']
        for _ in range(rounds):cy,log=round_step(v,cy);ps.extend(z['pair'] for z in log)
    else:
        e=CATALOG[w['index']] if w['type']=='catalogue' else w
        m={int(k):x for k,x in (w['mapping'] if w['type']=='catalogue' else w['context_mapping']).items()}
        rr=replay(v,e['patch'],e['pairs'],rounds,m);ps=[z['pair'] for z in rr['trace']]
    return ps

def run():
    rows=[];seen=set();stats=Counter()
    # Use inherited exact-cycle entries, but find actual growth from G102 screen.
    # Also test newly classified reachable growth boundaries.
    sources=[]
    for r in read('g095_cycle_growth.json'):
        u=fresh(r['initial']);k=canon(u)
        if k in seen:continue
        seen.add(k);w=screen(u)
        if w and len(u.active_pairs())>=2:sources.append((u,w,'inherited'))
        if len(sources)>=16:break
    for f in sorted(Path('.').glob('g102_new_*.json')):
        for r in read(f):
            z=r['closure'];w=z.get('witness');u=fresh(z['terminal'])
            k=canon(u)
            if w and k not in seen:seen.add(k);sources.append((u,w,'new'))
    for u,w,g in sources:
        seq=concrete_growth(u,w,8)
        for p in u.active_pairs():
            a=transport(u.state(),p,seq);stats.update(a['counts']);stats['cases']+=1
            stats['absorbed_cases']+=a['residual'] is None;stats['persistent_cases']+=a['residual'] is not None
            rows.append(dict(group=g,initial=u.state(),witness=w,other=p,pairs=seq,**a))
    return dict(stats=dict(stats),rows=rows)
if __name__=='__main__':
    x=run();write('g102_transport.json',x);print(x['stats'])
