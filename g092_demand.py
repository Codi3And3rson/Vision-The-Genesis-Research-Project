"""G092: native state-controlled routing and reserve-depletion handoff.
The observer only reads/clones; all post-initialization changes use rewrite.
"""
from genesis_kernel import Universe
from g064_recurrence import native_step
import g091_request as r
from g089_metabolism import key

MODES=('demand','idle','work')

def edges(u):return {tuple(sorted((a,b))) for a,b in u.wires.items()}
def project(u,omit):
    s=u.state();s['agents']=[x for x in s['agents'] if x[0] not in omit];s['wires']=[e for e in s['wires'] if all(p[0] not in omit for p in e)];return Universe.from_state(s)
def build(tree,mode='work',reserve=1,control=None):
    assert tree!=r.F and mode in MODES and reserve>=1
    u,lab,nodes,junc=r.build(tree);u.capacity+=4*(reserve+1);seed=1;root=nodes[''];p=u.wires.pop((seed,0));assert p==(root,0);u.wires.pop(p)
    S,G,A=[u.new_agent('gamma') for _ in range(3)];W=[];J=[]
    for i in range(reserve):
        w=u.new_agent('delta');j=u.new_agent('gamma');W.append(w);J.append(j)
        u.connect((w,1),(j,2));u.connect((w,2),(j,0))
        if i:u.connect((J[i-1],1),(w,0))
    u.connect((S,0),(G,0));u.connect((G,1),(root,0));u.connect((G,2),(W[0],0))
    if mode=='demand':u.connect((S,1),(J[-1],1));u.connect((S,2),(seed,0))
    else:u.connect((S,2),(J[-1],1));u.connect((S,1),(seed,0) if mode=='work' else (A,1))
    if mode=='idle':u.connect((A,2),(seed,0))
    else:u.connect((A,1),(A,2))
    if control=='bypass':
        assert mode=='work'
        # Last reserve cell bypass: replace J with direct W1 -> external port on S.
        j=J[-1];w=W[-1]
        for port in range(3):
            q=u.wires.pop((j,port));u.wires.pop(q)
        del u.agents[j];u.connect((w,1),(S,2))
    u.capacity=4*len(u.agents)+16;u.fuel=4*len(u.agents)+16;u.validate()
    return u,dict(seed=seed,root=root,S=S,G=G,A=A,W=W,J=J,lab=lab,nodes=nodes)

def context(u,l,tree):
    events,types,leaves,roots,requests=r.model(tree)
    hidden={a for a,(_,p) in l.items() if any(p.startswith(x) for x in roots)}
    internal={x:y for x,y in u.wires.items() if x[0] in hidden and y[0] in hidden};syms={a:u.agents[a] for a in hidden};nodes={p:a for a,(k,p) in l.items() if k=='resource'};rootids={nodes[x] for x in roots};retained={p:nodes[p+'r'] for p in requests if p+'r' in nodes}
    return u,l,events,types,leaves,hidden,internal,syms,rootids,retained

def audit(tree,mode='work',reserve=1,literal=False,limit=30000,trace=False,control=None):
    u,m=build(tree,mode,reserve,control);initial=u.state();seed,root,S,G,A,W,J=(m[k] for k in ('seed','root','S','G','A','W','J'));env=set(m['lab'])-{seed}|{G};envsig=sorted(e for e in edges(u) if any(p[0] in env for p in e));assert u.active_pairs()==[(S,G)]
    v=Universe.from_state(initial);first=native_step(v,(S,G));
    # Environment internal topology remains unchanged at selection.
    payload=set(m['lab'])-{seed};pe={e for e in edges(u) if all(p[0] in payload for p in e)}
    assert pe=={e for e in edges(v) if all(p[0] in payload for p in e)}
    if mode=='idle':
        assert not v.active_pairs() and v.wires[(root,0)]==(J[-1],1) and v.wires[(seed,0)]==(A,2) and v.wires[(A,1)]==(W[0],0)
        assert set(v.agents)==set(u.agents)-{S,G} and v.wires[(seed,1)]==(seed,2)
        # All surviving nodes form one component, not merely an isolated parked tree.
        reach={seed};todo=[seed]
        while todo:
            a=todo.pop()
            for p in range(3 if v.agents[a]!='epsilon' else 1):
                q=v.wires.get((a,p))
                if q and q[0] not in reach:reach.add(q[0]);todo.append(q[0])
        assert reach==set(v.agents)
        result=dict(tree=tree,mode=mode,reserve=reserve,orders=1,unsafe=0,wrong=0,bounded=0,states=2,peak=len(u.agents),rewrites=1,initial_agents=len(u.agents),final_agents=len(v.agents),births=0,consumed=2,resource_enabled_ticks=[],resource_used=False,retained_agents=len(payload),reserve_consumed=0,connected_retention=True,environment_signature=envsig)
        if trace:result.update(initial=initial,trace=[first],terminal=v.state())
        return result
    omit={A}|(set(W+J) if mode=='demand' else set());frozen=project(v,set(v.agents)-omit);assert all(not (set(p)&omit) for p in v.active_pairs());assert not any((x[0] in omit)!=(y[0] in omit) for x,y in v.wires.items())
    base=project(v,omit);t=tree;l=dict(m['lab'])
    if mode=='work':
        for i in range(reserve):t=r.R(t)
        l={a:(k,'r'*reserve+p) for a,(k,p) in l.items() if a!=seed};l[seed]=('carrier','')
        for i,(w,j) in enumerate(zip(W,J)):
            l[w]=('resource','r'*i)
            if j in base.agents:l[j]=('junction','r'*i)
    ctx=context(base,l,t);expected=r.setup(t)
    if control is None:assert key(base,l)[:-1]==key(expected[0],expected[1])[:-1]
    events,types=ctx[2:4];memo={};states=1;peak=len(u.agents);goodpath=None;badpath=None;enabled=set();final=None
    def visit(full,labels,done,hist):
        nonlocal states,peak,goodpath,badpath,final
        a=project(full,omit);k=(key(a,labels),frozenset(done))
        if not literal and k in memo:return memo[k]
        if states>=limit:return (0,0,0,1)
        states+=1;peak=max(peak,len(full.agents));out=[0,0,0,0];ps=full.active_pairs();bad=r.verify(a,labels,done,ctx)
        assert project(full,set(full.agents)-omit).agents==frozen.agents and edges(project(full,set(full.agents)-omit))==edges(frozen)
        assert all((x[0] in omit)==(y[0] in omit) for x,y in full.wires.items())
        if any(root in p for p in ps):
            enabled.add(full.tick)
            if mode=='work' and (any(w in full.agents for w in W+J) or any((e,'r'*i) not in done for i in range(reserve) for e in ('use','clean','request'))):bad='resource_enabled_before_reserve_depletion'
            g=next(x for p in ps if root in p for x in p if x!=root)
            if full.agents[g]!='gamma' or full.wires.get((g,1))!=(g,2):bad='incomplete_resource_carrier'
        if bad:
            out[1]=1
            if badpath is None:badpath=dict(reason=bad,pairs=hist,state=full.state())
        elif not ps:
            ok=r.terminal(a,labels,ctx,done);out[0 if ok else 2]=1
            if ok and goodpath is None:goodpath=hist;final=full.state()
        else:
            if control is None:assert {r.event_of(labels,p) for p in ps}=={e for e,d in events.items() if e not in done and d<=done}
            for p in ps:
                try:b,nl,e=r.advance(a,labels,p,types);w=Universe.from_state(full.state());w.rewrite(*p)
                except RuntimeError:out[3]+=1;continue
                assert project(w,omit).state()==b.state()
                for i,z in enumerate(visit(w,nl,done|{e},hist+[p])):out[i]+=z
        if not literal:memo[k]=tuple(out)
        return tuple(out)
    good,bad,wrong,bounded=visit(v,l,set(),[])
    result=dict(tree=tree,mode=mode,reserve=reserve,orders=good,unsafe=bad,wrong=wrong,bounded=bounded,states=states,peak=peak,rewrites=len(events)+1,initial_agents=len(u.agents),resource_enabled_ticks=sorted(enabled),resource_used=good>0,retained_agents=len(ctx[5]),reserve_consumed=2*reserve if mode=='work' and good else 0,connected_retention=False,environment_signature=envsig,counterexample=badpath)
    if final is not None:result.update(final_agents=len(final['agents']),births=final['next_id']-initial['next_id'],consumed=2*final['tick'])
    if trace and goodpath is not None:
        w=Universe.from_state(initial);log=[native_step(w,p) for p in [(S,G)]+goodpath];assert w.state()==final;result.update(initial=initial,trace=log,terminal=final)
    return result

def job_world(tree,reserve=1,jobs=1,busy=True):
    """Initialize the retained topology directly; only B's indexed wiring changes."""
    assert tree!=r.F and jobs>=1 and reserve>=1
    u,lab,nodes,junc=r.build(tree);u.capacity+=4*(reserve+jobs+1);seed=1;root=nodes[''];q=u.wires.pop((seed,0));u.wires.pop(q)
    A=u.new_agent('gamma');B=u.new_agent('gamma');W=[];J=[];K=[];L=[]
    for n,ws,js in ((reserve,W,J),(jobs,K,L)):
        for i in range(n):
            w=u.new_agent('delta');j=u.new_agent('gamma');ws.append(w);js.append(j)
            u.connect((w,1),(j,2));u.connect((w,2),(j,0))
            if i:u.connect((js[i-1],1),(w,0))
    for x,y in [((seed,0),(A,2)),((A,1),(W[0],0)),((J[-1],1),(root,0)),((L[-1],1),(A,0))]:u.connect(x,y)
    if busy:u.connect((B,1),(B,2));u.connect((B,0),(K[0],0))
    else:u.connect((B,0),(B,2));u.connect((B,1),(K[0],0))
    u.capacity=4*len(u.agents)+16;u.fuel=4*len(u.agents)+16;u.validate();return u,dict(seed=seed,root=root,A=A,B=B,W=W,J=J,K=K,L=L,lab=lab)

def job_audit(tree,reserve=1,jobs=1,busy=True,trace=False):
    u,m=job_world(tree,reserve,jobs,busy);initial=u.state();seed,root,A,B,W,J,K,L=(m[k] for k in ('seed','root','A','B','W','J','K','L'));payload=set(m['lab'])-{seed};envsig=sorted(e for e in edges(u) if any(p[0] in payload for p in e));saved={p:q for p,q in u.wires.items() if p[0] in payload};log=[];states=1;peak=len(u.agents)
    def retained(v):
        assert all(v.agents.get(a)==u.agents[a] for a in payload)
        assert {p:q for p,q in v.wires.items() if p[0] in payload}==saved
        assert all(root not in p for p in v.active_pairs())
    retained(u)
    if not busy:
        assert not u.active_pairs()
        out=dict(tree=tree,reserve=reserve,jobs=jobs,busy=busy,orders=1,states=1,rewrites=0,unsafe=0,resource_used=False,retained_agents=len(payload),initial_agents=len(u.agents),final_agents=len(u.agents),births=0,consumed=0,peak=peak,environment_signature=envsig)
        if trace:out.update(initial=initial,trace=[],terminal=initial)
        return out
    v=Universe.from_state(initial);carrier=B
    # Native diamond proof for each job and reserve cell, including the active gate.
    def cell(v,carrier,w,j,after,keep):
        nonlocal states,peak
        assert v.active_pairs()==[tuple(sorted((carrier,w)))] and v.wires[(carrier,1)]==(carrier,2)
        s=v.next_id;log.append(native_step(v,tuple(sorted((carrier,w)))));states+=1;peak=max(peak,len(v.agents));keep(v)
        pairs={tuple(sorted((s,s+1))),tuple(sorted((j,s+3)))};assert set(v.active_pairs())==pairs
        ends=[]
        for a,b in (sorted(pairs),list(reversed(sorted(pairs)))):
            q=Universe.from_state(v.state());q.rewrite(*a);states+=1;keep(q);assert q.active_pairs()==[b];q.rewrite(*b);ends.append(q.state())
        assert ends[0]==ends[1];states+=1
        for p in sorted(pairs):log.append(native_step(v,p))
        assert v.state()==ends[0] and v.wires[(s+2,1)]==(s+2,2) and v.wires[(s+2,0)]==(after,0)
        assert v.active_pairs()==[tuple(sorted((s+2,after)))];assert w not in v.agents and j not in v.agents
        if after!=root:keep(v)
        return s+2
    for i,(w,j) in enumerate(zip(K,L)):carrier=cell(v,carrier,w,j,K[i+1] if i+1<jobs else A,retained)
    assert all(x not in v.agents for x in [B]+K+L);retained(v)
    log.append(native_step(v,tuple(sorted((carrier,A)))));states+=1;retained(v)
    assert v.active_pairs()==[tuple(sorted((seed,W[0])))];assert v.wires[(seed,1)]==(seed,2)
    def until_reserve_end(q):
        # The final diamond's first intermediate state can rewire the root to
        # an auxiliary of the temporary delta, but cannot expose it early.
        assert all(q.agents.get(a)==u.agents[a] for a in payload)
        assert {p:z for p,z in q.wires.items() if p[0] in payload and p!=(root,0)}=={p:z for p,z in saved.items() if p!=(root,0)}
        assert all(root not in p for p in q.active_pairs())
    carrier=seed
    for i,(w,j) in enumerate(zip(W,J)):carrier=cell(v,carrier,w,j,W[i+1] if i+1<reserve else root,until_reserve_end)
    assert all(x not in v.agents for x in [A,B]+W+J+K+L)
    release_tick=v.tick
    # Exact labeled interface equality with an independently explored G091 suffix.
    labels=dict(m['lab']);del labels[seed];labels[carrier]=('carrier','');ctx=context(v,labels,tree);reference=r.setup(tree)
    assert key(v,labels)[:-1]==key(reference[0],reference[1])[:-1]
    suffix=r.audit(tree,trace=False);assert suffix['orders'] and not any(suffix[k] for k in ('unsafe','wrong','bounded'))
    # Native replay on the actual integrated graph, not just the reference.
    done=set();events,types=ctx[2:4]
    while (ps:=v.active_pairs()):
        assert r.verify(v,labels,done,ctx) is None
        p=ps[0];q,nl,e=r.advance(v,labels,p,types);log.append(native_step(v,p));assert v.state()==q.state();labels=nl;done.add(e);peak=max(peak,len(v.agents))
    assert r.verify(v,labels,done,ctx) is None and r.terminal(v,labels,ctx,done)
    out=dict(tree=tree,reserve=reserve,jobs=jobs,busy=busy,orders=2**(jobs+reserve)*suffix['orders'],states=states+suffix['states']-1,rewrites=v.tick,unsafe=0,resource_used=True,retained_agents=len(ctx[5]),initial_agents=len(u.agents),final_agents=len(v.agents),births=v.next_id-initial['next_id'],consumed=2*v.tick,peak=max(peak,suffix['peak']),peak_scope='exact serial prefix and exhaustive suffix',environment_signature=envsig,release_tick=release_tick,job_completion_tick=3*jobs,job_signal_reception_tick=3*jobs+1,suffix_orders=suffix['orders'],prefix_diamonds=jobs+reserve)
    if trace:out.update(initial=initial,trace=log,terminal=v.state())
    return out
