"""Present-only closed-quartet admission, conditional readout and independent strand projection."""
import json,itertools,random
from collections import Counter
from genesis_kernel import Universe,ARITY
from g143_guard import clone,wires,same,components,insert,discharge,KINDS
from g143_multi import boundary_projection,module
MATCHES=(((0,2),(1,3)),((0,3),(1,2)),((0,1),(2,3)))

def present(u):
    ds=[p for p in u.active_pairs() if all(u.agents[x]=='delta' for x in p)]
    return [tuple(sorted(p+q)) for p,q in itertools.combinations(ds,2)]

def matching(u,order):
    assert tuple(sorted(order)) in present(u)
    m=tuple(sorted((i,order.index(u.wires[a,0][0])) for i,a in enumerate(order) if i<order.index(u.wires[a,0][0])))
    assert m in MATCHES;return m

def install(parent,order,data,kind=None):
    assert tuple(sorted(order)) in present(parent)
    u=clone(data['resource']);f=[tuple(p) for p in data['ends']]
    mp={a:u.new_agent(s) for a,s in sorted(parent.agents.items())};rr=[[u.new_agent('delta') for _ in range(2)] for _ in order]
    tap={(a,i):r for a,rs in zip(order,rr) for i,r in enumerate(rs,1)}
    def endpoint(p):return (tap[p],1) if p in tap else (mp[p[0]],p[1])
    for a,b in wires(parent):u.connect(endpoint(a),endpoint(b))
    for (a,i),r in tap.items():u.connect((mp[a],i),(r,0))
    for i,r in enumerate(rr):u.connect((r[0],2),f[i])
    for i,j in ((0,1),(2,3)):u.connect((rr[i][1],2),(rr[j][1],2))
    # The above wiring is identical for all matchings. Only the observer and optional transparent mask use the present principal wires.
    m=matching(parent,order);idx=MATCHES.index(m);pp=[tuple(sorted((mp[order[i]],mp[order[j]]))) for i,j in m];rp=[tuple(sorted((rr[i][k],rr[j][k]))) for i,j in m for k in range(2)]
    g=insert(u,tuple((a,0) for a in pp[0]),tuple((a,0) for a in pp[1]),kind) if kind else None
    u.validate();return u,mp,rr,pp,rp,g,idx

def contract(u,pending):
    """Port-strand contraction without native rewrites; remove only pending delta pairs."""
    gone={a for q in pending for a in q};assert len(gone)==2*len(pending)
    ext={(a,i) for a,s in u.agents.items() if a not in gone for i in range(ARITY[s]+1)};allowed=ext|{(a,i) for a in gone for i in (1,2)};adj={p:[] for p in allowed}
    def link(a,b):adj[a].append(b);adj[b].append(a)
    for a,b in wires(u):
        if a in allowed and b in allowed:link(a,b)
        else:assert a not in ext and b not in ext,('external to removed principal',a,b)
    for a,b in pending:
        assert u.agents[a]==u.agents[b]=='delta'
        for i in (1,2):link((a,i),(b,i))
    v=Universe(capacity=u.capacity,fuel=u.fuel);v.agents={a:s for a,s in u.agents.items() if a not in gone};v.next_id=u.next_id;unseen=set(allowed)
    while unseen:
        p=unseen.pop();todo=[p];ends=[]
        while todo:
            p=todo.pop()
            if p in ext:ends.append(p)
            for q in adj[p]:
                if q in unseen:unseen.remove(q);todo.append(q)
        assert len(ends)<=2
        if len(ends)==2:v.connect(*ends)
    v.validate();return v

def native_completion(u,pending,gm):
    v=clone(u)
    if gm and gm['live']:v,_,_=discharge(v,gm['live'])
    rem=set(pending)
    while rem:
        ps=rem&set(v.active_pairs());assert ps;q=min(ps);assert v.rewrite(*q)=='delta-delta';rem.remove(q)
    return v

def projection(u,pending,gm):return contract(boundary_projection(u,[gm]) if gm else u,pending)

def target(parent,mp,order,data,idx):
    ref=clone(parent)
    for i,j in MATCHES[idx]:ref.rewrite(*sorted((order[i],order[j])))
    v=clone(data['branches'][idx]['initial']);v.agents.update({mp[a]:s for a,s in ref.agents.items()});v.next_id=max(mp.values())+1
    for (a,i),(b,j) in wires(ref):v.connect((mp[a],i),(mp[b],j))
    v.validate();return v

def run_trial(parent,order,core,data,kind,seed,delay=72,steps=192):
    rng=random.Random(seed);u,mp,rr,pp,rp,g,idx=install(parent,order,data,kind);root=u.state();gm=module(g) if g else None;pending=set(pp+rp);p0=set(pending);ref=target(parent,mp,order,data,idx);initial_projection=ref.state();assert same(projection(u,pending,gm),ref) and same(native_completion(u,pending,gm),ref)
    extra=6 if kind and kind.startswith('latent') else 2 if kind else 0;bound=core['maximum']+data['branches'][idx]['root_bound']+12+extra;peak=len(u.agents);stats=Counter();trace=[];completed_at=None
    initial_enabled_taps=len(set(pp)&set(u.active_pairs()));assert initial_enabled_taps==(0 if kind else 2)
    for j in range(steps):
        live=gm['live'] if gm else set();gone={a for q in pending for a in q};opts=u.active_pairs();assert opts
        special=[q for q in opts if q in pending or set(q)<=live];regular=[q for q in opts if q not in special]
        assert all(not(set(q)&(gone|live)) for q in regular);assert set(regular)<=set(ref.active_pairs());stats['enabled_regular_checks']+=len(regular);stats['enabled_special_checks']+=len(special)
        pool=regular if j<delay and regular else special if j>=delay+32 and (pending or live) else opts;assert pool
        q=rng.choice(pool);n=u.next_id;touch=any(a[0] in q and b[0] in gone|live for a,b in u.wires.items());rule=u.rewrite(*q);trace.append(q)
        if q in pending:
            assert rule=='delta-delta';pending.remove(q);stats['tap_steps' if q in pp else 'relay_steps']+=1
        elif set(q)<=live:
            gm['live'].difference_update(q);gm['live'].update(range(n,u.next_id));stats['guard_steps']+=1
        else:
            ref.next_id=n;assert ref.rewrite(*q)==rule;stats['regular_steps']+=1
            if touch:stats['boundary_touch_'+rule]+=1
        assert same(projection(u,pending,gm),ref);stats['strand_checks']+=1
        if j%8==0 or q in special:assert same(native_completion(u,pending,gm),ref);stats['native_completion_checks']+=1
        assert len(u.agents)==len(ref.agents)+2*len(pending)+(len(gm['live']) if gm else 0);assert len(u.agents)<=bound;peak=max(peak,len(u.agents))
        if not pending and (not gm or not gm['live']) and completed_at is None:completed_at=j+1
    assert completed_at and same(u,ref)
    internal=sum(bool(a[0] in order and b[0] in order and a[1] and b[1]) for a,b in wires(parent))
    return dict(parent=core['id'],order=order,branch=idx,kind=kind,root=root,initial_projection=initial_projection,taps=pp,relays=rr,relay_pairs=rp,guard=g,trace=trace,output=u.state(),stats=dict(stats),peak=peak,bound=bound,completed_at=completed_at,initial_enabled_taps=initial_enabled_taps,internal_aux_wires=internal,seed=seed,initial_components=len(components(clone(root))))

def local(data):
    rows=[]
    for m in MATCHES:
        for geometry in ('external','internal','free'):
            u=Universe(capacity=1024,fuel=100000);aa=[u.new_agent('delta') for _ in range(4)]
            for i,j in m:u.connect((aa[i],0),(aa[j],0))
            if geometry=='internal':u.connect((aa[0],1),(aa[1],2));u.connect((aa[2],1),(aa[3],2))
            for a in aa:
                for i in (1,2):
                    if (a,i) not in u.wires and not(geometry=='free' and i==2):u.connect((a,i),(u.new_agent('epsilon'),0))
            for kind in (None,*KINDS):
                v,mp,rr,pp,rp,g,idx=install(u,aa,data,kind);gm=module(g) if g else None;pend=set(pp+rp);p=projection(v,pend,gm);n=native_completion(v,pend,gm);assert same(p,n) and same(p,target(u,mp,aa,data,idx));rows.append(dict(branch=idx,geometry=geometry,guard=kind,projected_population=len(p.agents)))
    return rows

def main():
    data=json.load(open('g144_branches.json'));cores=json.load(open('g136_cores.json'))['rows'];rng=random.Random(144001);rows=[];survey=[]
    for c in cores:
        u=clone(c['min_state']);count=Counter();chosen=[];eligible=0
        for j in range(512):
            cand=present(u);count[str(len(cand))]+=1
            if cand:
                eligible+=1
                if len(chosen)<6 and (not chosen or j-chosen[-1][0]>=24):chosen.append((j,u.state(),rng.choice(cand)))
            u.rewrite(*rng.choice(u.active_pairs()))
        assert len(chosen)==6;survey.append(dict(parent=c['id'],frontiers=512,eligible=eligible,candidate_counts=dict(count),selected=[j for j,_,_ in chosen]))
        for j,st,quartet in chosen:
            u=clone(st)
            for b in range(3):
                order=next(p for p in itertools.permutations(quartet) if matching(u,p)==MATCHES[b]);kind=(None,*KINDS)[len(rows)%5]
                r=run_trial(u,order,c,data,kind,rng.randrange(2**32));r['frontier']=j;rows.append(r)
        print(c['id'],eligible,len(rows),flush=True)
    s=Counter()
    for r in rows:s.update(r['stats'])
    z=dict(survey=survey,rows=rows,stats=dict(s),branches=dict(Counter(str(r['branch']) for r in rows)),guards=dict(Counter(str(r['kind']) for r in rows)),local=local(data))
    json.dump(z,open('g144_conditional.json','w'),indent=2);print('TOTAL',dict(s),flush=True)
if __name__=='__main__':main()
