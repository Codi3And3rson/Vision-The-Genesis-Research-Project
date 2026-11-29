"""Fair construction completion and retained hereditary template, native rewrites only."""
from g182_research import *
from g165_causal import Tagged


def audit(row,policy,seed,prefix=None):
    reg={};r=Tagged(Universe.from_state(row['initial']),reg)
    events=[r.step(tuple(p)) for p in row['trace']];target=set(events)
    assert len(events)==len(target) and r.u.state()==row['final']
    s=Tagged(Universe.from_state(row['initial']),reg);rng=random.Random(seed)
    seen=set();order=[];trace=[];rank={};rounds=0;hit=None
    def step(p):
        nonlocal hit
        e=s.step(tuple(p));assert e not in seen;seen.add(e);order.append(e);trace.append(list(p))
        assert not free(s.u)
        if e in target:rank[e]=rounds
        if seen==target:assert s.tagged_state()==r.tagged_state();hit=len(trace)
    if prefix is not None:
        for p in prefix:step(p)
        prefix_len=len(trace);prefix_complete=target<=seen
        for e in events:
            if e in seen:continue
            inv={b:a for a,b in s.tags.items()};p=tuple(sorted(inv[x] for x in e));assert p in s.u.active_pairs();step(p)
    else:
        prefix_len=0;prefix_complete=False
        while not target<=seen:
            ps=s.u.active_pairs();assert ps;rounds+=1
            if policy=='reverse':ps.reverse()
            elif policy=='shuffle':rng.shuffle(ps)
            for p in ps:step(p)
            assert rounds<=len(events) and len(trace)<20000 and len(s.u.agents)<15000
        assert all(rank[e]<=i for i,e in enumerate(events,1))
    residual=[e for e in order if e not in target]
    branch={r.tags[a]:i for i,ids in enumerate(row['outputs']) for a in ids}
    branch.update({r.tags[a]:len(row['outputs']) for a in row.get('archive_ids',[])})
    assert set(branch)==set(r.tags.values())
    counts=collections.Counter();bounds={i:[len(ids),len(ids)] for i,ids in enumerate(row['outputs'])}
    for e in residual:
        i,j=(branch.pop(t) for t in e);assert i==j and i<len(row['outputs'])
        before=r.u.next_id;r.step_event(e);counts[i]+=1
        for a in range(before,r.u.next_id):branch[r.tags[a]]=i
        pop=sum(x==i for x in branch.values());bounds[i]=[min(bounds[i][0],pop),max(bounds[i][1],pop)]
    assert r.tagged_state()==s.tagged_state()
    return dict(policy=policy,seed=seed,construction=len(events),rounds=rounds,steps=len(trace),residual=len(residual),branch_steps=dict(counts),branch_bounds=bounds,exact_causal_boundary=hit,prefix_len=prefix_len,prefix_complete=prefix_complete,trace=trace,final=s.u.state())


def chain(orig,m,seed):
    n=len(orig.agents);q,qr=quote(orig);u=Universe(capacity=30000,fuel=1000000);ids=attach(u,q);root=ids[qr]
    contexts=[context(u,n) for _ in range(m)];ds=[u.new_agent('delta') for _ in range(m)]
    anchor=u.new_agent('delta');u.connect((anchor,0),(anchor,1));u.connect((root,0),(ds[0],0))
    for i,d in enumerate(ds):
        u.connect((d,1),(contexts[i][0],0));u.connect((d,2),((ds[i+1],0) if i+1<m else (anchor,2)))
    initial=u.state();trace=[];rng=random.Random(seed);cost=[]
    def step(p):
        u.rewrite(*p);trace.append(list(p));assert not free(u)
    def drain(pred):
        while True:
            ps=[p for p in u.active_pairs() if pred(p)]
            if not ps:return
            step(rng.choice(ps))
    allctx=set().union(*(x[2] for x in contexts))
    for i,d in enumerate(ds):
        protected=allctx|set(ds[i+1:])|{anchor};before=len(trace);drain(lambda p:not set(p)&protected)
        cost.append(len(trace)-before);assert cost[-1]==27*n//2-1
    _,archive=rooted(u,anchor);assert len(archive)==9*n and mapping(q,component(u,set(archive)-{anchor}))
    saved=component(u,set(archive)).state();groups=[]
    for _,mods,_ in contexts:
        group=[]
        for g,d,kind,service,caps in mods:
            start=u.next_id;before=len(trace);step((g,d));new=list(range(start,start+4));out=new[2] if kind=='gamma' else new[0];local=set(new+service+caps)-{out}
            while True:
                ps=[p for p in u.active_pairs() if set(p)<=local]
                if not ps:break
                at=u.next_id;step(ps[0]);local.update(range(at,u.next_id))
            assert not local.intersection(u.agents) and len(trace)-before==6;group.append(out)
        groups.append(group)
    protected=set(sum(groups,[]));drain(lambda p:not set(p)&protected);drain(lambda p:any(u.agents[a]=='epsilon' for a in p))
    outs=[]
    for group in groups:
        live=[a for a in group if a in u.agents];assert verify_mapping(orig,component(u,set(live)),dict(zip(canonical_order(orig),live)));outs.append(live)
    assert set(u.agents)==set(sum(outs,[]))|set(archive)
    assert all(component(u,set(archive)).state()[k]==saved[k] for k in ('agents','wires'))
    assert len(initial['agents'])==(26*m+9)*n and len(trace)==m*(75*n//2-2) and len(u.agents)==(m+9)*n
    assert set(u.agents)&{a for a,_ in initial['agents']}=={anchor}
    return dict(n=n,copies=m,seed=seed,initial=initial,trace=trace,final=u.state(),original=orig.state(),outputs=outs,archive_ids=archive,copy_cost=cost)


def run():
    rows=[r for r in read('g182_results.json')['rows'] if 'initial' in r];items=read('g174_daughters.json')['rows'];fair=[];prefix=[];chains=[];stats=collections.Counter()
    for i,row in enumerate(rows):
        for j,p in enumerate(('forward','reverse','shuffle')):
            z=audit(row,p,183000+3*i+j);z.update(index=i,label=row['label'],copies=row['copies']);fair.append(z)
            stats.update(fair_trials=1,fair_steps=z['steps'],fair_residual=z['residual'],fair_rounds=z['rounds'],fair_exact_boundaries=int(z['exact_causal_boundary'] is not None))
        print('fair',i,row['label'],row['copies'],[(z['rounds'],z['residual']) for z in fair[-3:]],flush=True)
    for i,row in enumerate(read('g182_schedule.json')['rows']):
        ref=next(x for x in rows if x['label']==row['label'] and x['copies']==1);assert ref['initial']==row['initial']
        z=audit(ref,'prefix',183100+i,prefix=row['trace']);z.update(index=i,label=row['label'],prior_policy=row['policy']);prefix.append(z)
        stats.update(prefix_trials=1,prefix_steps=z['prefix_len'],prefix_already_complete=int(z['prefix_complete']),prefix_extra=z['steps']-z['prefix_len'],prefix_residual=z['residual'])
    for i,item in enumerate(items):
        for m in (1,3):
            ref=chain(Universe.from_state(item['root']),m,183200+2*i+m);ref['label']=item['label'];z=audit(ref,'shuffle',183300+2*i+m);chains.append(dict(reference=ref,fair=z));stats.update(chain_trials=1,chain_outputs=m,chain_reference_steps=len(ref['trace']),chain_fair_steps=z['steps'],chain_residual=z['residual'],retained_quotes=1,consumed_copiers=m)
            print('chain',item['label'],m,z['rounds'],z['residual'],flush=True)
    return dict(stats=dict(stats),fair=fair,prefix=prefix,chains=chains)
if __name__=='__main__':
    z=run();open('g183_results.json','w').write(json.dumps(z,separators=(',',':'))+'\n');print(z['stats'])
