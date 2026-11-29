"""Recursive native fanout of a single hereditary description into finite decoders."""
from g184_research import *
from g184_audit import check_ledger
from g064_recurrence import canon,matchings
from itertools import product

def fanout(orig,depth,seed,inner=None,recurrent=None):
    n=len(orig.agents); E=sum(s=='epsilon' for s in orig.agents.values());k=2**depth
    q,qr,order=quote3(orig);u=Universe(capacity=100000,fuel=1000000);r=attach(u,q)[qr];contexts=[];ctxids=set()
    for _ in range(k):
        before=set(u.agents);c,groups=context3(u,n);contexts.append((c,groups));ctxids.update(set(u.agents)-before)
    def branch(cs):
        if len(cs)==1:return cs[0][0]
        d=u.new_agent('delta');half=len(cs)//2
        for p,sub in enumerate((cs[:half],cs[half:]),1):u.connect((d,p),(branch(sub),0))
        return d
    u.connect((r,0),(branch(contexts),0));initial=u.state();trace=[];counts=collections.Counter();rng=random.Random(seed);peak=len(u.agents)
    def step(p):
        nonlocal peak
        rule=u.rewrite(*p);counts[rule]+=1;trace.append(list(p));peak=max(peak,len(u.agents));return rule
    def drain(pred):
        while True:
            ps=[p for p in u.active_pairs() if pred(p)]
            if not ps:return
            step(rng.choice(ps))
    drain(lambda p:not set(p)&ctxids);copy_steps=len(trace);assert copy_steps==(k-1)*(39*n//2-1)
    delivered=[];payload=component(u,set(u.agents)-ctxids)
    for c,_ in contexts:
        r2=u.wires[(c,0)][0];code,agents=rooted(payload,r2);assert code==rooted(q,qr)[0];delivered+=agents
    assert len(set(delivered))==k*len(q.agents)==len(delivered)
    candidates=[]
    for _,groups in contexts:
        rows=[]
        for mg,md,me in groups:
            row=[]
            for g,d,kind,service,caps in (mg,md):
                at=u.next_id;start=len(trace);step((g,d));new=list(range(at,at+4));out=new[2] if kind=='gamma' else new[0];local=set(new+service+caps)-{out}
                while True:
                    ps=[p for p in u.active_pairs() if set(p)<=local]
                    if not ps:break
                    at=u.next_id;step(ps[0]);local.update(range(at,u.next_id))
                assert not local.intersection(u.agents) and len(trace)-start==6;row.append(out)
            g,e,cap=me;at=u.next_id;step((g,e));step((at+1,cap));row.append(at);rows.append(row)
        candidates.append(sum(rows,[]))
    protected=set(sum(candidates,[]));drain(lambda p:not set(p)&protected);drain(lambda p:any(u.agents[a]=='epsilon' for a in p) and not set(p)<=protected)
    machines=[]
    for group in candidates:
        out=[a for a in group if a in u.agents];assert len(out)==n and verify_mapping(orig,component(u,set(out)),dict(zip(order,out)));machines.append(out)
    assert set(u.agents)==set(sum(machines,[])) and not set(u.agents)&{a for a,_ in initial['agents']}
    assert len(initial['agents'])==(36*k+13)*n-2 and len(trace)==copy_steps+k*(32*n+E-1)
    machine_final=u.state();construct_steps=len(trace);inner_outputs=[];archives=[];continuations=[]
    if inner:
        for machine in machines:
            ref=Universe.from_state(inner['initial']);m=dict(zip(order,machine))
            for a,b in inner['trace']:
                at=u.next_id;st=ref.next_id;rule=ref.rewrite(a,b);assert step((m[a],m[b]))==rule
                for x,y in zip(range(st,ref.next_id),range(at,u.next_id)):m[x]=y
            assert ref.state()==inner['final'] and verify_mapping(ref,component(u,{m[a] for a in ref.agents}),{a:m[a] for a in ref.agents})
            inner_outputs.extend([[m[a] for a in group] for group in inner['outputs']]);archives.extend([m[a] for a in inner['archive_ids']])
        target=Universe.from_state(inner['original']);assert all(verify_mapping(target,component(u,set(out)),dict(zip(canonical_order(target),out))) for out in inner_outputs)
        assert not set(sum(inner_outputs,[]))&set(sum(machines,[])) and set(u.agents)==set(sum(inner_outputs,[]))|set(archives)
    operation_final=u.state();operation_steps=len(trace)
    if recurrent:
        target=Universe.from_state(recurrent['initial'])
        for out in inner_outputs:
            live=set(out);m=dict(zip(canonical_order(target),out));start=len(trace);bounds=[len(out),len(out)]
            for _ in range(16):
                ref=Universe.from_state(recurrent['initial']);old=set(live)
                for a,b in recurrent['pairs']:
                    at=u.next_id;st=ref.next_id;rule=ref.rewrite(a,b);assert step((m[a],m[b]))==rule;live.difference_update((m[a],m[b]));live.update(range(at,u.next_id))
                    for x,y in zip(range(st,ref.next_id),range(at,u.next_id)):m[x]=y
                    bounds=[min(bounds[0],len(live)),max(bounds[1],len(live))]
                m={int(a):m[b] for a,b in recurrent['mapping'].items()};assert verify_mapping(target,component(u,live),m) and not old&live
            continuations.append(dict(cycles=16,steps=len(trace)-start,bounds=bounds,final_ids=sorted(live)))
        assert set(u.agents)==set(archives)|set(sum((x['final_ids'] for x in continuations),[]))
    assert not free(u);check_ledger(initial,u.state(),counts)
    return dict(n=n,epsilon=E,depth=depth,copies=k,seed=seed,quote_agents=len(q.agents),literal_quote_agents=k*len(q.agents),literal_initial=k*(49*n-2),initial=initial,trace=trace,copy_steps=copy_steps,construct_steps=construct_steps,machine_final=machine_final,machines=machines,original=orig.state(),inner_outputs=inner_outputs,archives=archives,operation_steps=operation_steps,operation_final=operation_final,continuations=continuations,final=u.state(),rules=dict(counts),peak=peak)

def components(u):
    unseen=set(u.agents);out=[]
    while unseen:
        _,ids=rooted(u,min(unseen));s=set(ids);unseen-=s;out.append(s)
    return out

def small_roots():
    seen=set();raw=0;roots=[]
    for tail in product(ARITY,repeat=2):
        if 'epsilon' not in tail:continue
        kinds=('gamma','delta')+tail;ports=[(a,p) for a,s in enumerate(kinds,1) for p in range(ARITY[s]+1) if (a,p) not in ((1,0),(2,0))]
        for pairs in matchings(ports,False):
            u=Universe(capacity=10000,fuel=1000000)
            for s in kinds:u.new_agent(s)
            u.connect((1,0),(2,0))
            for a,b in pairs:u.connect(a,b)
            if len(rooted(u,1)[1])!=4:continue
            raw+=1;key=canon(u)
            if key in seen:continue
            seen.add(key);roots.append(u)
    return raw,roots

def closure_screen(root,rounds=24,popcap=128):
    u=Universe.from_state(root.state());hist={canon(u):0};trace=[];rows=[];hits=[];cert=[];maxcomp=1;maxactive=1;peak=len(u.agents);status='round_cap'
    for r in range(1,rounds+1):
        ps=u.active_pairs()
        if not ps:status='normal';break
        if len(u.agents)+2*len(ps)>popcap:status='population_cap';break
        for p in ps:
            u.rewrite(*p);trace.append(list(p));peak=max(peak,len(u.agents));cs=components(u)
            if len(cs)>1:
                for ids in cs:
                    if len(ids)==len(root.agents) and mapping(root,component(u,ids)):hits.append(dict(step=len(trace),parent=sorted(ids),other=[sorted(s) for s in cs if s!=ids]))
            maxcomp=max(maxcomp,len(cs));maxactive=max(maxactive,len({next(i for i,s in enumerate(cs) if a in s) for a,b in u.active_pairs()}))
        cs=components(u);active=u.active_pairs();a=len({next(i for i,s in enumerate(cs) if x in s) for x,y in active});rows.append([r,len(u.agents),len(cs),a,len(trace)])
        key=canon(u) if len(u.agents)<=32 else None
        if key is not None and key in hist:status='cycle';cert=[hist[key],r];break
        if key is not None:hist[key]=r
    return dict(initial=root.state(),trace=trace,final=u.state(),rounds=rows,status=status,cycle=cert,peak=peak,max_components=maxcomp,max_active=maxactive,productive_hits=hits)

def run_screen():
    raw,roots=small_roots();rng=random.Random(185002);more=[];seen={canon(x) for x in roots}
    for n in (6,8,10,12):
        count=0
        while count<16:
            u=random3(n,rng)
            if 'epsilon' not in u.agents.values() or not any({u.agents[a],u.agents[b]}=={'gamma','delta'} for a,b in u.active_pairs()):continue
            key=canon(u)
            if key in seen:continue
            seen.add(key);more.append(u);count+=1
    rows=[closure_screen(x) for x in roots+more];return dict(raw_connected=raw,exhaustive_roots=len(roots),sampled_roots=len(more),rows=rows)

if __name__=='__main__':
    import sys
    mode=sys.argv[1]
    if mode=='screen':z=run_screen()
    elif mode=='small':
        rng=random.Random(185001);rows=[]
        for n in (2,4,6,10):
            for d in (1,2,3):
                row=fanout(random3(n,rng),d,185100+n*10+d);rows.append(row);print('small',n,d,row['construct_steps'],flush=True)
        z=dict(rows=rows)
    elif mode=='machine':
        item=read('g064_results.json')['witnesses'][0];target=Universe.from_state(item['initial']);ref=chain(target,1,185201);row=fanout(Universe.from_state(ref['initial']),1,185202,ref,item);z=dict(reference=ref,row=row)
    else:raise ValueError(mode)
    open('g185_'+mode+'.json','w').write(json.dumps(z,separators=(',',':'))+'\n');print(mode,'complete',flush=True)
