"""G-182: copyable executable switch encoding and uniform newborn resource decoder.
All graph edits precede first rewrite. Scheduling never reads target species.
"""
import collections, random, json
from genesis_kernel import Universe, ARITY
from g181_research import attach, component, canonical_order
from g180_research import free, read, norm, continuation
from g064_recurrence import rooted, mapping, verify_mapping


def tree(u, terminals, mirror=False):
    """Balanced gamma tree; None leaves return unconnected auxiliary tips."""
    tips=[]
    def rec(items):
        if len(items)==1:return items[0]
        x=u.new_agent('gamma'); k=len(items)//2
        for p,part in zip((2,1) if mirror else (1,2),(items[:k],items[k:])):
            y=rec(part)
            if y is None:tips.append((x,p))
            else:u.connect((x,p),y)
        return (x,0)
    root=rec(terminals);return root,tips


def quote(orig):
    order=canonical_order(orig);n=len(order);assert n%2==0 and not free(orig)
    u=Universe(capacity=30000,fuel=1000000);root,tips=tree(u,[None]*(9*n));assert len(tips)==9*n
    # Each row: gamma candidate ports 0..2, delta candidate ports 0..2, three erase sinks.
    rows={a:i for i,a in enumerate(order)}
    def tip(a,p):return tips[9*rows[a]+3*(orig.agents[a]=='delta')+p]
    for a,b in orig.wires.items():
        if a<b:u.connect(tip(*a),tip(*b))
    for i,a in enumerate(order):
        j=3*(orig.agents[a]=='gamma')
        for p in range(3):u.connect(tips[9*i+j+p],tips[9*i+6+p])
    assert free(u)==[root] and not u.active_pairs();return u,root[0]


def module(u,kind):
    """Produce a single newborn binary agent through six native events.
    The returned three terminals become its indexed ports after reduction.
    Both module types are installed in every record regardless of its data.
    """
    g=u.new_agent('gamma');d=u.new_agent('delta');u.connect((g,0),(d,0))
    emit,other=(d,g) if kind=='gamma' else (g,d)
    service=[u.new_agent('delta' if kind=='gamma' else 'gamma') for _ in range(2)]
    caps=[u.new_agent('epsilon') for _ in range(3)]
    u.connect((emit,2),(caps[0],0));ports=[(emit,1)]
    for i,s in enumerate(service,1):
        u.connect((other,i),(s,0));p=1 if kind=='gamma' else 2
        ports.append((s,p));u.connect((s,3-p),(caps[i],0))
    return ports,(g,d,kind,service,caps)


def context(u,n):
    start=set(u.agents);terms=[];modules=[]
    for _ in range(n):
        for kind in ('gamma','delta'):
            p,m=module(u,kind);terms+=p;modules.append(m)
        terms += [(u.new_agent('epsilon'),0) for _ in range(3)]
    root,tips=tree(u,terms,True);assert not tips
    return root[0],modules,set(u.agents)-start


def run_trial(orig,copies,policy,seed,keep=False,items=None):
    n=len(orig.agents);q,r=quote(orig);u=Universe(capacity=30000,fuel=1000000);m=attach(u,q);r=m[r];contexts=[context(u,n) for _ in range(copies)]
    if copies==1:u.connect((r,0),(contexts[0][0],0))
    else:
        assert copies==2;d=u.new_agent('delta');u.connect((r,0),(d,0))
        for i,(c,_,_) in enumerate(contexts,1):u.connect((d,i),(c,0))
    initial=u.state();assert not free(u);trace=[];rules=collections.Counter();peak=len(u.agents);rng=random.Random(seed)
    def step(p):
        nonlocal peak
        rules[u.rewrite(*p)]+=1;trace.append(p);peak=max(peak,len(u.agents));assert not free(u)
    def drain(pred):
        for _ in range(100000):
            ps=[p for p in u.active_pairs() if pred(p)]
            if not ps:return
            step(ps[0] if policy=='min' else ps[-1] if policy=='max' else rng.choice(ps))
        raise AssertionError('cap')
    if copies==2:
        protected=set().union(*(x[2] for x in contexts));drain(lambda p:not set(p)&protected)
    copy_steps=len(trace);assert copy_steps==(0 if copies==1 else 27*n//2-1)
    # Run each fixed resource module; no knowledge of which candidate is selected.
    candidates=[];births=[]
    for _,mods,_ in contexts:
        group=[]
        for g,d,kind,service,caps in mods:
            start=u.next_id;before=len(trace);step((g,d));new=list(range(start,start+4));out=new[2] if kind=='gamma' else new[0]
            # restrict local cleanup to module's internal agents, leaving selected candidate untouched
            local=set(new+service+caps)-{out}
            # erasure can create additional epsilons; include them as part of module
            while True:
                ps=[p for p in u.active_pairs() if set(p)<=local]
                if not ps:break
                at=u.next_id;step(ps[0]);local.update(range(at,u.next_id))
            assert not local.intersection(u.agents) and len(trace)-before==6
            assert u.agents[out]==kind;group.append(out);births.append(out)
        candidates.append(group)
    birth_steps=len(trace)-copy_steps;protected=set(births)
    # Route without letting either candidate species interact. Then erase only candidates with caps.
    before=len(trace);drain(lambda p:not set(p)&protected);route_steps=len(trace)-before
    assert route_steps==copies*(9*n-1)
    before=len(trace);drain(lambda p:any(u.agents[a]=='epsilon' for a in p));erase_steps=len(trace)-before
    assert erase_steps==copies*3*n
    order=canonical_order(orig);outs=[]
    for group in candidates:
        live=[a for a in group if a in u.agents];assert len(live)==n
        z=component(u,set(live));assert verify_mapping(orig,z,dict(zip(order,live)));assert not free(z);outs.append(live)
    assert set(u.agents)==set(sum(outs,[]));assert not set(u.agents)&{a for a,_ in initial['agents']}
    final=u.state();assert birth_steps==12*n*copies
    row=dict(n=n,copies=copies,policy=policy,seed=seed,copy_steps=copy_steps,birth_steps=birth_steps,route_steps=route_steps,erase_steps=erase_steps,steps=len(trace),peak=peak,initial_agents=len(initial['agents']),final_agents=len(u.agents),rules=dict(rules),newborn_outputs=n*copies,outputs=outs)
    if keep:row.update(initial=initial,trace=trace,final=final,original=orig.state())
    if items:
        # Audit continuation in same live universe, not a reconstructed external net.
        from g181_demo import live_continue
        row['continuation_steps']=sum(live_continue(u,items,o) for o in outs)
        if keep:row['continuation_final']=u.state()
    return row


def random_graph(n,rng):
    while True:
        u=Universe(capacity=30000,fuel=1000000);ids=[u.new_agent(rng.choice(('gamma','delta'))) for _ in range(n)];ports=[(a,p) for a in ids for p in range(3)];rng.shuffle(ports)
        for i in range(0,len(ports),2):u.connect(ports[i],ports[i+1])
        if len(rooted(u,ids[0])[1])==n:return u


def run():
    rng=random.Random(182001);rows=[];stats=collections.Counter();sources=[]
    for item in read('g174_daughters.json')['rows']:sources.append((item['label'],Universe.from_state(item['root']),item))
    for n in (2,4,6,8,12,20):
        for i in range(3):sources.append((f'random:{n}:{i}',random_graph(n,rng),None))
    # Same topology with reversed species as counterfactual, and homogeneous extremes.
    base=random_graph(6,rng)
    for label,transform in [('all-gamma',lambda s:'gamma'),('all-delta',lambda s:'delta'),('mixed',lambda s:s),('flipped',lambda s:'gamma' if s=='delta' else 'delta')]:
        st=base.state();st['agents']=[[a,transform(s)] for a,s in st['agents']];sources.append((label,Universe.from_state(st),None))
    for label,orig,item in sources:
        for copies in (1,2):
            for policy in ('min','max','random'):
                row=run_trial(orig,copies,policy,rng.randrange(10**8),keep=bool(policy=='random' and (item or label in ('all-gamma','all-delta'))),items=item)
                row['label']=label;rows.append(row);stats.update(trials=1,outputs=copies,newborn_outputs=row['newborn_outputs'],steps=row['steps'],copy_steps=row['copy_steps'],birth_steps=row['birth_steps'],route_steps=row['route_steps'],erase_steps=row['erase_steps'],continuation_steps=row.get('continuation_steps',0))
    return dict(stats=dict(stats),rows=rows)

if __name__=='__main__':
    data=run();open('g182_results.json','w').write(json.dumps(data,separators=(',',':'))+'\n');print(data['stats'])
