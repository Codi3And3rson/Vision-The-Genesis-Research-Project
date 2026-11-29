"""Independent forward endpoint-chasing verification of sampled rejections;
replay actual donor controls without the construction projection observer."""
from g158_inverse import *
from g143_guard import same
from g156_alt import alt_transfer
import g158_search,g158_bridge
from g158_donation import audit
from g158_bypass import verify_case

def forward(st,ev,m,dm,d,seed=None):
    W=[{} for _ in st];P=set(m.values());D=set(dm.values());inv={b:a for a,b in m.items()}
    try:
        if seed:merge(W[0],seed)
        for x,y in wires(d):put(W[-1],(dm[x[0]],x[1]),(dm[y[0]],y[1]))
        for t,(p,ids) in enumerate(ev):put(W[t],(p[0],0),(p[1],0))
        for _ in range(64):
            n=0
            for a,b in edges(W[0]):n+=put(W[-1],(m[a[0]],a[1]),(m[b[0]],b[1]))
            for a,b in edges(W[-1]):
                if (a[0] in D)!=(b[0] in D):raise Conflict('cross')
                if a[0] in P:n+=put(W[0],(inv[a[0]],a[1]),(inv[b[0]],b[1]))
            for t,(p,ids) in enumerate(ev):n+=merge(W[t+1],alt_transfer(W[t],st[t],p,ids))
            if not n:return 'not_excluded'
        return 'limit'
    except Conflict:return 'excluded'

def search_recheck(module,expected):
    c=collections.Counter();orig=module.solve_bi
    def wrapped(st,ev,m,dm,d,**kw):
        q=orig(st,ev,m,dm,d,**kw);z=forward(st,ev,m,dm,d,kw.get('seed'));c[z]+=1;c['cases']+=1;assert q['status'].startswith('reject_')
        return q
    module.solve_bi=wrapped
    try:z=module.run()
    finally:module.solve_bi=orig
    assert json.loads(json.dumps(z))==expected
    return dict(c)

def run():
    c=collections.Counter();rows=load('g158_donation.json')['rows']
    for r in rows:
        u=clone(r['root']);initial=set(u.agents)
        for p in r['trace']:u.rewrite(*p);assert len(u.agents)<=r['bound'];c['native_construction_steps']+=1
        assert u.state()==r['final'];assert set(u.agents)&initial==set(r['donor_ids']);assert len(components(u))==2
        s,ei,ef,c0=audit(r['root'],r['trace'],r['donor_ids'],u);assert s==r['stats'];assert (ei,ef,c0)==(r['initial_old_edges'],r['final_old_edges'],r['initial_cut']);c['donor_audits']+=1
        for t in r['continuation']:
            v=sub(u,set(t['ids']));ids=set(v.agents);turn=None
            for i,p in enumerate(t['trace']):
                v.rewrite(*p);c['continuation_steps']+=1
                if turn is None and not(ids&set(v.agents)):turn=i+1
            assert same(v,clone(t['final'])) and turn==t['turnover'];c['independent_components']+=1
        if r['old']==12:verify_case(r);c['bypass_cases']+=1
    # json normalize in-memory tuples for equality with evidence.
    return dict(native=dict(c),sampled=search_recheck(g158_search,load('g158_search.json')),bridge=search_recheck(g158_bridge,load('g158_bridge.json')))
if __name__=='__main__':dump('g158_verify.json',run());print(load('g158_verify.json'))
