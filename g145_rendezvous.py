"""Present-only native annihilation-strand rendezvous. No future trace is consulted."""
import itertools,random,json
from collections import Counter
from g144_conditional import clone,wires,same,components,matching,MATCHES,Universe,ARITY

# Every port is a vertex. Native wires plus virtual annihilation auxiliary splices
# form degree <= 2 paths/cycles; all external ports and pending principals are terminals.
def strands(u,pending):
    pending=tuple(tuple(sorted(p)) for p in pending);owner={a:q for q in pending for a in q};assert len(owner)==2*len(pending)
    adj={(a,i):[] for a,s in u.agents.items() for i in range(ARITY[s]+1)}
    def link(a,b,tag):adj[a].append((b,tag));adj[b].append((a,tag))
    for a,b in wires(u):link(a,b,None)
    for a,b in pending:
        s=u.agents[a];assert s==u.agents[b] and s in ('gamma','delta')
        for i in (1,2):link((a,i),(b,3-i if s=='gamma' else i),(a,b))
    assert all(len(v)<=2 for v in adj.values())
    unseen=set(adj);paths=[]
    while unseen:
        p=unseen.pop();todo=[p];ends=[];tags=set()
        while todo:
            p=todo.pop()
            if p[0] not in owner or p[1]==0:ends.append(p)
            for q,t in adj[p]:
                if t is not None:tags.add(t)
                if q in unseen:unseen.remove(q);todo.append(q)
        assert len(ends)<=2
        paths.append((tuple(sorted(ends)),frozenset(tags)))
    return paths

def certificate(u,pending):
    pending=set(tuple(sorted(q)) for q in pending);owner={a:q for q in pending for a in q};deps={q:set() for q in pending};seen=set()
    v=Universe(capacity=u.capacity,fuel=u.fuel);v.agents={a:s for a,s in u.agents.items() if a not in owner};v.next_id=u.next_id
    for ends,tags in strands(u,pending):
        internal=[p for p in ends if p[0] in owner]
        if internal:
            assert len(ends)==len(internal)==2 and all(i==0 for a,i in internal)
            a,b=(p[0] for p in internal);q=owner[a];assert owner[b]==q and q not in seen;seen.add(q);deps[q].update(tags)
        elif len(ends)==2:v.connect(*ends)
    assert seen==pending
    rem=set(pending);order=[]
    while rem:
        ready=sorted(q for q in rem if not deps[q]&rem);assert ready,('cyclic rendezvous',rem)
        order.extend(ready);rem.difference_update(ready)
    v.validate();return v,deps,order

def native(u,pending):
    v=clone(u);left=set(tuple(q) for q in pending);seq=[]
    while left:
        ready=left&set(v.active_pairs());assert ready
        q=min(ready);assert v.rewrite(*q) in ('gamma-gamma','delta-delta');left.remove(q);seq.append(q)
    return v,seq

def acquire(u):
    """Compute latent delta pairs by current active-annihilation paths only.
    Each option is (four tap IDs, minimal gate set, number of newly activated pairs).
    No replay, parent labels, or period data are read by this function.
    """
    active=[q for q in u.active_pairs() if u.agents[q[0]]==u.agents[q[1]] and u.agents[q[0]] in ('gamma','delta')]
    current=[(q,frozenset()) for q in active if u.agents[q[0]]=='delta'];owners={a for q in active for a in q};latent=[]
    for ends,tags in strands(u,active):
        if len(ends)==2 and tags and all(i==0 and a not in owners and u.agents[a]=='delta' for a,i in ends):latent.append((tuple(a for a,i in ends),tags))
    results=set()
    for (p,g),(q,h) in itertools.combinations(current+latent,2):
        taps=tuple(sorted(p+q));gates=g|h
        if len(set(taps))!=4 or not gates or set(taps)&{a for r in gates for a in r}:continue
        results.add((taps,tuple(sorted(gates)),int(bool(g))+int(bool(h))))
    return sorted(results,key=lambda r:(-r[2],len(r[1]),r[0],r[1]))

def install(parent,order,gates,data):
    """Same eight-relay wiring as G144, but initial tap principals need not be active."""
    assert any(t==tuple(sorted(order)) and g==tuple(gates) for t,g,_ in acquire(parent))
    pv,_=native(parent,gates);idx=MATCHES.index(matching(pv,order));u=clone(data['resource']);f=[tuple(p) for p in data['ends']]
    mp={a:u.new_agent(s) for a,s in sorted(parent.agents.items())};rr=[[u.new_agent('delta') for _ in range(2)] for _ in order];tap={(a,i):r for a,rs in zip(order,rr) for i,r in enumerate(rs,1)}
    def endpoint(p):return (tap[p],1) if p in tap else (mp[p[0]],p[1])
    for a,b in wires(parent):u.connect(endpoint(a),endpoint(b))
    for (a,i),r in tap.items():u.connect((mp[a],i),(r,0))
    for i,r in enumerate(rr):u.connect((r[0],2),f[i])
    for i,j in ((0,1),(2,3)):u.connect((rr[i][1],2),(rr[j][1],2))
    gp=[tuple(sorted(mp[a] for a in q)) for q in gates];pp=[tuple(sorted((mp[order[i]],mp[order[j]]))) for i,j in MATCHES[idx]];rp=[tuple(sorted((rr[i][k],rr[j][k]))) for i,j in MATCHES[idx] for k in range(2)]
    # Independent target: parental gates then taps, and resource selected branch.
    for i,j in MATCHES[idx]:pv.rewrite(*sorted((order[i],order[j])))
    ref=clone(data['branches'][idx]['initial']);ref.agents.update({mp[a]:s for a,s in pv.agents.items()});ref.next_id=u.next_id
    for (a,i),(b,j) in wires(pv):ref.connect((mp[a],i),(mp[b],j))
    u.validate();ref.validate();return u,ref,gp,pp,rp,idx

def trial(parent,order,gates,core,data,seed,steps=128):
    u,ref,gp,pp,rp,idx=install(parent,order,gates,data);root=u.state();initial=ref.state();pending=set(gp+pp+rp);p0=set(pending);v,deps,topo=certificate(u,pending);assert same(v,ref) and same(native(u,pending)[0],ref)
    initial_taps=len(set(pp)&set(u.active_pairs()));assert initial_taps<2
    # Both future partners fixed by internal principal strands; no edits after initialization.
    bound=core['maximum']+data['branches'][idx]['root_bound']+2*len(pending);rng=random.Random(seed);stats=Counter();trace=[];peak=len(u.agents);completed=None;activation=[];ever=set(set(pp)&set(u.active_pairs()))
    for j in range(steps):
        opts=u.active_pairs();assert opts;special=[q for q in opts if q in pending];regular=[q for q in opts if q not in pending];gone={a for q in pending for a in q}
        assert all(not set(q)&gone for q in regular);assert set(regular)<=set(ref.active_pairs())
        stats['regular_options']+=len(regular);stats['special_options']+=len(special)
        pool=regular if j<32 and regular else special if pending and j>=64 else opts
        q=rng.choice(pool);n=u.next_id;touch=any(a[0] in q and b[0] in gone for a,b in u.wires.items());rule=u.rewrite(*q);trace.append(q)
        if q in pending:pending.remove(q);stats['gate_steps' if q in gp else 'tap_steps' if q in pp else 'relay_steps']+=1
        else:
            ref.next_id=n;assert ref.rewrite(*q)==rule;stats['ordinary_steps']+=1
            if touch:stats['boundary_'+rule]+=1
        v,d,t=certificate(u,pending);assert same(v,ref);stats['strand_checks']+=1
        if j%8==0 or q in p0:assert same(native(u,pending)[0],ref);stats['native_checks']+=1
        assert len(u.agents)==len(ref.agents)+2*len(pending) and len(u.agents)<=bound
        for p in set(pp)&set(u.active_pairs())-ever:activation.append((j+1,p));ever.add(p)
        peak=max(peak,len(u.agents))
        if not pending and completed is None:completed=j+1
    assert completed and not pending and same(u,ref) and len(ever)==2
    return dict(parent=core['id'],order=order,gates=gates,branch=idx,root=root,initial_projection=initial,gate_pairs=gp,tap_pairs=pp,relay_pairs=rp,dependencies=[[q,sorted(d)] for q,d in sorted(deps.items())],topological_order=topo,initial_taps=initial_taps,activation=activation,trace=trace,output=u.state(),stats=dict(stats),bound=bound,peak=peak,completed=completed,seed=seed)

def main():
    data=json.load(open('g144_branches.json'));cores=json.load(open('g136_cores.json'))['rows'];rng=random.Random(145001);rows=[];survey=[]
    for c in cores:
        u=clone(c['min_state']);cnt=Counter();chosen={}
        for j in range(512):
            cand=acquire(u);cnt['frontiers']+=1;cnt['eligible']+=bool(cand);cnt['candidates']+=len(cand)
            if cand:
                cnt['both_latent_frontiers']+=any(r[2]==2 for r in cand)
                for taps,gates,new in cand:
                    cnt[f'latent_{new}']+=1
                    key=(new,len(gates));
                    if key not in chosen:chosen[key]=(u.state(),taps,gates,j)
            u.rewrite(*rng.choice(u.active_pairs()))
        # Retain each available latent-depth class, with all three port assignments. Fixed increasing order is included in holdout below.
        for k,(st,taps,gates,j) in sorted(chosen.items()):
            p=clone(st);pv,_=native(p,gates)
            for idx in range(3):
                order=next(q for q in itertools.permutations(taps) if matching(pv,q)==MATCHES[idx]);r=trial(p,order,gates,c,data,rng.randrange(2**32));r['frontier']=j;rows.append(r)
        survey.append(dict(parent=c['id'],counts=dict(cnt),classes=[list(k) for k in sorted(chosen)]));print(c['id'],dict(cnt),'witnesses',len(rows),flush=True)
    stats=Counter()
    for r in rows:stats.update(r['stats'])
    json.dump(dict(survey=survey,rows=rows,stats=dict(stats)),open('g145_rendezvous.json','w'),indent=2);print('TOTAL',len(rows),dict(stats),flush=True)
if __name__=='__main__':main()
