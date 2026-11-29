"""G091: native request cells, generic tree payloads, immutable runtime kernel."""
from genesis_kernel import Universe
from g064_recurrence import native_step
from g089_metabolism import key
from random import Random
from functools import lru_cache
F='F'; E='E'
def D(l=F,r=F):return ('D',l,r)
def H(p):return ('H',p)
def R(p=F):return ('R',p)

def build(tree,control=None):
    u=Universe(capacity=100000,fuel=100000);seed=u.new_agent('gamma');u.connect((seed,1),(seed,2));labs={seed:('carrier','')};nodes={};junc={}
    def add(s,k,p):
        a=u.new_agent(s);labs[a]=(k,p);return a
    def rec(t,p):
        if t==F:return None
        k=t if t==E else t[0];a=add({'D':'delta','R':'delta','H':'gamma',E:'epsilon'}[k],'resource',p);nodes[p]=a
        if k=='R':
            j=add('gamma','junction',p);junc[p]=j
            u.connect((a,1),(j,2));u.connect((a,2),(j,0));b=rec(t[1],p+'r')
            if b is not None:u.connect((j,1),(b,0))
            if control=='bypass' and p=='':
                for i in range(3):
                    x=u.wires.pop((j,i),None)
                    if x is not None:u.wires.pop(x)
                del u.agents[j];del labs[j]
                if b is not None:u.connect((a,1),(b,0))
        elif k=='D':
            for i in (1,2):
                b=rec(t[i],p+str(i))
                if b is not None:u.connect((a,i),(b,0))
        elif k=='H':
            b=rec(t[1],p+'h')
            if b is not None:u.connect((a,1),(b,0))
        return a
    a=rec(tree,'')
    if a is not None:u.connect((seed,0),(a,0))
    u.capacity=4*len(u.agents)+8;u.fuel=4*len(u.agents)+8;u.validate();return u,labs,nodes,junc

def model(tree):
    events={};types={};leaves=set();hidden=set();requests=set()
    def go(t,p,enable,prevclean):
        if t==F:leaves.add(p);return
        k=t if t==E else t[0];types[p]=k;use=('use',p);events[use]=frozenset(enable)
        if k in ('D','R',E):
            clean=('clean',p);events[clean]=frozenset({use}|set(prevclean))
        if k=='D':
            go(t[1],p+'1',{use},{clean});go(t[2],p+'2',{use},{clean})
        if k=='R':
            requests.add(p);req=('request',p);events[req]=frozenset({use});go(t[1],p+'r',{clean,req},set())
        if k=='H' and t[1]!=F:hidden.add(p+'h')
    go(tree,'',set(),set());return events,types,leaves,hidden,requests

def advance(v,l,p,types):
    x,y=p;lx,ly=l[x],l[y];kind={lx[0],ly[0]};s=v.next_id
    w=Universe.from_state(v.state());w.rewrite(*p);m={a:k for a,k in l.items() if a in w.agents}
    assert lx[1]==ly[1];path=lx[1]
    if kind=={'carrier','resource'}:
        typ=types[path];event=('use',path)
        if typ=='D':m.update({s:('d1',path),s+1:('d2',path),s+2:('carrier',path+'1'),s+3:('carrier',path+'2')})
        elif typ=='R':m.update({s:('d1',path),s+1:('d2',path),s+2:('carrier',path+'r'),s+3:('signal',path)})
        elif typ==E:m.update({s:('d1',path),s+1:('d2',path)})
    elif kind=={'signal','junction'}:event=('request',path)
    elif kind=={'d1','d2'}:event=('clean',path)
    else:raise AssertionError((p,lx,ly))
    assert set(m)==set(w.agents) and len(set(m.values()))==len(m)
    return w,m,event

def setup(tree,control=None):
    u,l,nodes,junc=build(tree,control);events,types,leaves,roots,requests=model(tree)
    hidden={a for a,(_,p) in l.items() if any(p.startswith(r) for r in roots)}
    internal={x:y for x,y in u.wires.items() if x[0] in hidden and y[0] in hidden};syms={a:u.agents[a] for a in hidden};rootids={nodes[r] for r in roots}
    retained={p:nodes[p+'r'] for p in requests if p+'r' in nodes}
    return u,l,events,types,leaves,hidden,internal,syms,rootids,retained

def verify(v,l,done,ctx):
    original,labels,events,types,leaves,hidden,internal,syms,rootids,retained=ctx
    for a,s in syms.items():
        if v.agents.get(a)!=s:return 'unused_resource_consumed'
        for i in range(1 if s=='epsilon' else 3):
            x=(a,i);y=v.wires.get(x)
            if x in internal:
                if y!=internal[x]:return 'unused_resource_rewired'
            elif a in rootids and i==0:
                if y and (y[1]==0 or y[0] in hidden):return 'unused_resource_enabled'
            elif y is not None:return 'unused_resource_rewired'
    closed=[];pairs=v.active_pairs()
    for p,a in sorted(retained.items(),key=lambda item:len(item[0])):
        if ('request',p) not in done and not any(p.startswith(q+'r') for q in closed):
            closed.append(p)
            for i,(_,path) in labels.items():
                if not path.startswith(p+'r'):continue
                if v.agents.get(i)!=original.agents[i]:return 'retained_payload_changed'
                for port in range(1 if original.agents[i]=='epsilon' else 3):
                    x=(i,port)
                    if v.wires.get(x)!=original.wires.get(x):return 'retained_payload_rewired'
            if any(a in q for q in pairs):return 'payload_enabled_before_request'
    for a,b in pairs:
        for x,y in ((a,b),(b,a)):
            k,p=l[x]
            if k=='resource' and p.endswith('r'):
                par=p[:-1]
                if ('request',par) not in done or ('clean',par) not in done or l[y]!=('carrier',p) or v.agents[y]!='gamma' or v.wires.get((y,1))!=(y,2):return 'premature_payload'
    return None

def event_of(l,p):
    a,b=[l[x] for x in p];k={a[0],b[0]};assert a[1]==b[1]
    assert k in ({'carrier','resource'},{'signal','junction'},{'d1','d2'})
    return ('use' if k=={'carrier','resource'} else 'request' if k=={'signal','junction'} else 'clean',a[1])

def terminal(v,l,ctx,done):
    _,_,events,_,leaves,hidden,_,_,rootids,_=ctx
    if done!=set(events):return False
    seen=set()
    for a,s in v.agents.items():
        if a in hidden:
            if a in rootids and (a,0) in v.wires:return False
            continue
        k,p=l[a]
        if k!='carrier' or p not in leaves or p in seen or s!='gamma' or v.wires.get((a,1))!=(a,2) or (a,0) in v.wires:return False
        seen.add(p)
    return seen==leaves

def retention_prefix(u,l,tree):
    """Preinitialization inverse splice; one native rewrite establishes storage."""
    assert tree[0]=='R' and tree[1]!=F
    t=next(i for i,z in l.items() if z==('resource',''));j=next(i for i,z in l.items() if z==('junction',''));seed=next(i for i,z in l.items() if z==('carrier',''));p=u.wires[(j,1)]
    for x in ((seed,0),(j,1)):
        y=u.wires.pop(x);u.wires.pop(y)
    a,b=(u.new_agent('gamma') for _ in range(2))
    for x,y in [((a,0),(b,0)),((a,1),p),((b,2),(j,1)),((a,2),(seed,0)),((b,1),(t,0))]:u.connect(x,y)
    u.validate();assert u.active_pairs()==[(a,b)]
    initial=u.state();log=native_step(u,(a,b));assert u.wires[(j,1)]==p and u.active_pairs()==[tuple(sorted((seed,t)))]
    return initial,log

def audit(tree,literal=False,limit=100000,trace=False,control=None,retain=False):
    ctx=setup(tree,control);u,l,events,*_=ctx;prefix=[];initial=u.state()
    if retain:
        assert control is None
        initial,ev=retention_prefix(u,l,tree);prefix=[ev]
    memo={};states=len(prefix);peak=max(len(u.agents),len(initial['agents']));goodpath=None;badpath=None;early_requests=set();req_ready=set()
    def visit(v,l,done,hist):
        nonlocal states,peak,goodpath,badpath
        k=(key(v,l),frozenset(done))
        if not literal and k in memo:return memo[k]
        if states>=limit:return (0,0,0,1)
        states+=1;peak=max(peak,len(v.agents));out=[0,0,0,0];bad=verify(v,l,done,ctx);pairs=v.active_pairs()
        if bad:
            out[1]=1
            if badpath is None:badpath=dict(reason=bad,pairs=hist,state=v.state())
        elif not pairs:
            ok=terminal(v,l,ctx,done);out[0 if ok else 2]=1
            if ok and goodpath is None:goodpath=hist
        else:
            if control is None:
                expected={e for e,d in events.items() if e not in done and d<=done};actual={event_of(l,p) for p in pairs};assert actual==expected,(actual,expected,tree)
            for p in pairs:
                if 'signal' in {l[a][0] for a in p}:
                    a=next(a for a in p if l[a][0]=='signal');(req_ready if v.wires.get((a,1))==(a,2) else early_requests).add(l[a][1])
                try:w,m,e=advance(v,l,p,ctx[3])
                except RuntimeError:out[3]+=1;continue
                for i,n in enumerate(visit(w,m,done|{e},hist+[p])):out[i]+=n
        if not literal:memo[k]=tuple(out)
        return tuple(out)
    good,bad,wrong,bounded=visit(u,l,set(),[])
    r=dict(tree=tree,orders=good,unsafe=bad,wrong=wrong,bounded=bounded,states=states,peak=peak,initial_agents=len(initial['agents']),requests=len(model(tree)[4]),protected_agents=len(ctx[5]),survivors=len(ctx[4]),rewrites=len(events)+len(prefix),retention_prefix=retain,early_request_paths=sorted(early_requests),ready_request_paths=sorted(req_ready),counterexample=badpath)
    if trace and goodpath is not None:
        v=Universe.from_state(initial);log=[native_step(v,ev['pair']) for ev in prefix]+[native_step(v,p) for p in goodpath];r.update(initial=initial,trace=log,terminal=v.state(),births=v.next_id-initial['next_id'],consumed=2*v.tick,final_agents=len(v.agents))
    return r

def run(tree,seed=0,mode='random',trace=False):
    ctx=setup(tree);u,l,events,*_=ctx;initial=u.state();done=set();rng=Random(seed);peak=len(u.agents);log=[];early=0;checks=0
    while (pairs:=u.active_pairs()):
        assert verify(u,l,done,ctx) is None
        assert {event_of(l,p) for p in pairs}=={e for e,d in events.items() if e not in done and d<=done}
        q=rng.choice(pairs) if mode=='random' else sorted(pairs,key=lambda p:(event_of(l,p)[0]!=('clean' if mode=='cleanup_first' else 'request'),p))[0]
        if event_of(l,q)[0]=='request' and ('clean',event_of(l,q)[1]) not in done:early+=1
        w,m,e=advance(u,l,q,ctx[3]);done.add(e)
        if trace:
            replay=Universe.from_state(u.state());log.append(native_step(replay,q));assert replay.state()==w.state()
        u,l=w,m;peak=max(peak,len(u.agents));checks+=1
    assert verify(u,l,done,ctx) is None and terminal(u,l,ctx,done)
    r=dict(seed=seed,mode=mode,initial_agents=len(initial['agents']),peak=peak,final_agents=len(u.agents),births=u.next_id-initial['next_id'],consumed=2*u.tick,rewrites=u.tick,requests=len(model(tree)[4]),protected_agents=len(ctx[5]),survivors=len(ctx[4]),requests_before_cleanup=early,protected_checks=checks)
    if trace:r.update(initial=initial,trace=log,terminal=u.state())
    return r
