"""Finite resource-funded reserve renewal, unchanged native kernel.
C = gamma controller; R = gamma reserve. Work consumes R, exposes C to
supply S. S and its adapter A produce C' and a protected later-born R'.
Observers never mutate the executing graph except through Universe.rewrite.
"""
from genesis_kernel import Universe
from g064_recurrence import native_step
from collections import Counter
from itertools import permutations


def build(n,mode='busy',missing=None,bypass=None):
    assert n>=1 and mode in ('busy','idle','empty')
    assert missing is None or 0<=missing<n
    assert bypass is None or 0<=bypass<n
    u=Universe(capacity=4*n+16,fuel=8*n+16)
    c=u.new_agent('gamma');r=u.new_agent('gamma') if mode!='empty' else None
    stages=[]
    for i in range(n):
        w,s=u.new_agent('gamma'),u.new_agent('delta')
        a,j=(None,None) if i==bypass else (u.new_agent('delta'),u.new_agent('gamma'))
        stages.append((w,s,a,j))
    u.connect((c,1),(c,2));u.connect((c,0),(stages[0][0],1))
    if r is not None:
        if mode=='idle':u.connect((r,0),(r,2));u.connect((r,1),(stages[0][0],0))
        else:u.connect((r,1),(r,2));u.connect((r,0),(stages[0][0],0))
    for i,(w,s,a,j) in enumerate(stages):
        if i!=missing:u.connect((w,2),(s,0))
        if a is not None:
            u.connect((s,2),(a,0));u.connect((a,1),(j,2));u.connect((a,2),(j,0))
        if i+1<n:
            nw=stages[i+1][0];u.connect((s,1),(nw,1));u.connect((j,1) if j else (s,2),(nw,0))
    u.validate();return u,c,r,stages


def loop(u,a):return u.agents.get(a)=='gamma' and u.wires.get((a,1))==(a,2)
def clone(u):return Universe.from_state(u.state())
def pair(a,b):return tuple(sorted((a,b)))

def one_cycle(v,c,r,stage,next_w,trace=False):
    """Enumerate all enabled local orders, stopping at the exact next boundary.
    Explicit birth IDs identify the controller, reserve, and intermediate lineage.
    All paths must converge to the same port-indexed boundary (up to birth IDs).
    """
    w,s,a,j=stage;assert loop(v,c) and loop(v,r) and v.active_pairs()==[pair(r,w)]
    counts=Counter();ends=[];bad=[];peak=len(v.agents);states=0
    def visit(u,C,R,mid,history,events):
        nonlocal states,peak
        states+=1;peak=max(peak,len(u.agents));ps=u.active_pairs()
        # Any activation of the next work gateway must see both native-born loops.
        if next_w is not None and any(next_w in p for p in ps):
            if not (C and R and loop(u,C) and loop(u,R) and ps==[pair(R,next_w)] and not any(x in u.agents for x in (w,s,a,j,c,r)) and events=={'work','supply','supply_cleanup','adapter','adapter_cleanup','relay'}):
                counts['unsafe']+=1;bad.append(dict(pairs=history,state=u.state(),reason='premature next work'));return
        if C and R and loop(u,C) and loop(u,R) and not any(x in u.agents for x in (w,s,a,j,c,r)):
            if events!={'work','supply','supply_cleanup','adapter','adapter_cleanup','relay'} or ps!=([pair(R,next_w)] if next_w else []) or u.wires.get((C,0))!=((next_w,1) if next_w else None) or u.wires.get((R,0))!=((next_w,0) if next_w else None):
                counts['wrong']+=1;return
            counts['good']+=1;ends.append((u,C,R,history));return
        if not ps:counts['wrong']+=1;return
        for p in ps:
            z=clone(u);start=z.next_id;syms={z.agents[x] for x in p};nc,nr,nm=C,R,mid
            if w in p:
                assert p==pair(r,w) and loop(u,r) and loop(u,c);ev='work'
            elif s in p:
                assert p==pair(c,s) and 'work' in events and r not in u.agents and loop(u,c);ev='supply';nc=start+2;nm=start+3
            elif a is not None and a in p:
                assert p==pair(mid,a);ev='adapter';nr=start+2
            elif j is not None and j in p:ev='relay'
            elif syms=={'delta'}:ev='supply_cleanup' if 'supply_cleanup' not in events else 'adapter_cleanup'
            else:counts['wrong']+=1;continue
            assert ev not in events
            z.rewrite(*p)
            if ev=='work':assert r not in z.agents and w not in z.agents and z.active_pairs()==[pair(c,s)]
            if ev=='supply':assert nc in z.agents and nm in z.agents and c not in z.agents
            visit(z,nc,nr,nm,history+[p],events|{ev})
    visit(v,None,None,None,[],set())
    # All successful local schedules must agree exactly on successor identities and state.
    if ends:
        z,C,R,h=ends[0]
        assert all((q.state(),x,y)==(z.state(),C,R) for q,x,y,_ in ends)
        return dict(counts=dict(counts),states=states,peak=peak,paths=[e[3] for e in ends],counterexample=bad[0] if bad else None),z,C,R
    return dict(counts=dict(counts),states=states,peak=peak,paths=[],counterexample=bad[0] if bad else None),None,None,None


def audit(n,mode='busy',missing=None,bypass=None,trace=False):
    u,c,r,stages=build(n,mode,missing,bypass);initial=u.state();v=clone(u);peak=len(u.agents);paths=1;states=0;log=[];records=[];completed=0;stalled=None
    if mode!='busy':
        assert not v.active_pairs();stalled=mode
    else:
        for i,st in enumerate(stages):
            w,s,a,j=st;assert loop(v,c) and loop(v,r) and v.active_pairs()==[pair(r,w)]
            # Check dormant stock and future work agents retain their original kinds.
            for z in stages[i:]:
                for x in z:
                    if x:assert v.agents[x]==u.agents[x]
            if i==missing:
                log.append(native_step(v,pair(r,w)));assert not v.active_pairs() and loop(v,c) and (c,0) not in v.wires and r not in v.agents;stalled='deprived';break
            if i==bypass:
                # No adapter: native second gamma immediately reaches next work unready.
                assert i+1<n
                log.append(native_step(v,pair(r,w)));start=v.next_id;log.append(native_step(v,pair(c,s)));q=pair(start+3,stages[i+1][0]);assert q in v.active_pairs() and not loop(v,start+3) and not loop(v,start+2)
                stalled='unsafe_bypass';break
            out,z,C,R=one_cycle(v,c,r,st,stages[i+1][0] if i+1<n else None)
            assert out['counts']=={'good':5},out
            # Replay one representative exact native path on full graph.
            oldc,oldr=c,r
            for p in out['paths'][0]:log.append(native_step(v,p))
            assert z.state()==v.state();c,r=C,R;completed+=1;states+=out['states'];paths*=5;peak=max(peak,out['peak'])
            records.append(dict(cycle=i+1,old_controller=oldc,old_reserve=oldr,new_controller=c,new_reserve=r,resource=s,adapter=a,work_tick=v.tick-5,refill_tick=v.tick,local_orders=5,local_prefix_visits=out['states']))
    out=dict(cycles=n,mode=mode,missing=missing,bypass=bypass,completed=completed,stalled=stalled,orders=paths if stalled!='unsafe_bypass' else 0,local_prefix_visits=states,initial_agents=len(u.agents),final_agents=len(v.agents),peak=max(peak,max((x['agents'] for x in log),default=0)),rewrites=v.tick,births=v.next_id-u.next_id,consumed=2*v.tick,controller=c,reserve=r if r in v.agents else None,records=records,enabled=v.active_pairs())
    assert out['initial_agents']+out['births']-out['consumed']==out['final_agents']
    if not stalled:assert set(v.agents)=={c,r} and not v.active_pairs() and loop(v,c) and loop(v,r)
    if trace:out.update(initial=initial,trace=log,terminal=v.state())
    return out


def variable_world(depths,mode='busy',missing=None):
    """Separate fixed work interface from variable environmental stock grammar."""
    assert depths and min(depths)>=1
    u=Universe(capacity=8+4*len(depths)+4*sum(depths),fuel=16+8*len(depths)+8*sum(depths))
    c=u.new_agent('gamma');r=u.new_agent('gamma');st=[]
    for k in depths:
        w=u.new_agent('gamma');s=u.new_agent('delta');aj=[(u.new_agent('delta'),u.new_agent('gamma')) for _ in range(k)];st.append((w,s,aj))
    u.connect((c,1),(c,2));u.connect((c,0),(st[0][0],1))
    if mode=='idle':u.connect((r,0),(r,2));u.connect((r,1),(st[0][0],0))
    else:u.connect((r,1),(r,2));u.connect((r,0),(st[0][0],0))
    for i,(w,s,aj) in enumerate(st):
        if i!=missing:u.connect((w,2),(s,0))
        u.connect((s,2),(aj[0][0],0))
        for k,(a,j) in enumerate(aj):
            u.connect((a,1),(j,2));u.connect((a,2),(j,0))
            if k+1<len(aj):u.connect((j,1),(aj[k+1][0],0))
        if i+1<len(st):u.connect((s,1),(st[i+1][0],1));u.connect((aj[-1][1],1),(st[i+1][0],0))
    u.validate();return u,c,r,st


def variable_audit(depths,mode='busy',missing=None,trace=False):
    """Enumerate the first six-rewrite renewal boundary, then prove each
    additional adapter's native diamond. No host graph changes during execution."""
    u,c,r,st=variable_world(depths,mode,missing);initial=u.state();v=clone(u);log=[];records=[];paths=1;visits=0;peak=len(v.agents);stalled=None
    def step(p):
        nonlocal peak
        log.append(native_step(v,p));peak=max(peak,len(v.agents))
    if mode=='idle':assert not v.active_pairs();stalled='idle'
    else:
        for i,(w,s,aj) in enumerate(st):
            assert loop(v,c) and loop(v,r) and v.active_pairs()==[pair(r,w)]
            future={x for W,S,A in st[i+1:] for x in [W,S]+[a for q in A for a in q]}
            frozen={p:q for p,q in v.wires.items() if p[0] in future and q[0] in future}
            oldc,oldr=c,r
            if i==missing:
                step(pair(r,w));assert not v.active_pairs() and loop(v,c) and r not in v.agents;stalled='deprived';break
            # First supply/adapter can overlap. Enumerate all schedules to adapter-1 completion.
            firsta,firstj=aj[0];nw=st[i+1][0] if i+1<len(st) else None
            target=aj[1][0] if len(aj)>1 else nw
            # A variable target differs from a work gateway: controller is already
            # docked at nw aux1, and the ready reserve carrier enters next adapter.
            ends=[];counter=Counter();localpeak=len(v.agents)
            def dfs(q,C=None,R=None,M=None,done=frozenset(),hist=()):
                nonlocal visits,localpeak
                visits+=1;localpeak=max(localpeak,len(q.agents));ps=q.active_pairs()
                assert all(q.agents.get(x)==u.agents[x] for x in future)
                assert {p:z for p,z in q.wires.items() if p[0] in future and z[0] in future}==frozen
                if nw and nw!=target:assert not any(nw in p for p in ps)
                if target and any(target in p for p in ps):
                    assert C and R and loop(q,C) and loop(q,R) and len(done)==6 and ps==[pair(R,target)]
                if len(done)==6:
                    assert loop(q,C) and loop(q,R) and ps==([pair(R,target)] if target else [])
                    assert q.wires.get((C,0))==((nw,1) if nw else None)
                    assert q.wires.get((R,0))==((target,0) if target else None)
                    ends.append((q,C,R,hist));return
                assert ps
                for p in ps:
                    z=clone(q);b=z.next_id;nc,nr,nm=C,R,M
                    if w in p:assert p==pair(r,w) and loop(q,r);e='work'
                    elif s in p:assert p==pair(c,s) and 'work' in done and r not in q.agents and loop(q,c);e='supply';nc=b+2;nm=b+3
                    elif firsta in p:assert p==pair(M,firsta);e='adapter';nr=b+2
                    elif firstj in p:e='relay'
                    else:assert all(q.agents[x]=='delta' for x in p);e='clean1' if 'clean1' not in done else 'clean2'
                    assert e not in done;z.rewrite(*p)
                    if e=='work':assert z.active_pairs()==[pair(c,s)] and r not in z.agents
                    dfs(z,nc,nr,nm,done|{e},hist+(p,))
            dfs(v);assert len(ends)==5
            z,c,r,h=ends[0];assert all((q.state(),C,R)==(z.state(),c,r) for q,C,R,_ in ends)
            for p in h:step(p)
            assert v.state()==z.state();paths*=5;peak=max(peak,localpeak)
            for k,(a,j) in enumerate(aj[1:],1):
                after=aj[k+1][0] if k+1<len(aj) else nw
                assert loop(v,c) and loop(v,r) and v.active_pairs()==[pair(r,a)]
                b=v.next_id;step(pair(r,a));visits+=1
                p1,p2=pair(b,b+1),pair(j,b+3);assert set(v.active_pairs())=={p1,p2}
                zz=[]
                for p,q in ((p1,p2),(p2,p1)):
                    z=clone(v);z.rewrite(*p);visits+=1;assert z.active_pairs()==[q];z.rewrite(*q);zz.append(z.state());visits+=1
                assert zz[0]==zz[1]
                step(p1);step(p2);assert v.state()==zz[0];r=b+2;paths*=2
                assert loop(v,c) and loop(v,r) and v.active_pairs()==([pair(r,after)] if after else [])
            assert v.wires.get((r,0))==((nw,0) if nw else None)
            assert oldc not in v.agents and oldr not in v.agents and all(x not in v.agents for x in [w,s]+[a for q in aj for a in q])
            records.append(dict(cycle=i+1,depth=len(aj),old_controller=oldc,old_reserve=oldr,new_controller=c,new_reserve=r,refill_tick=v.tick))
    out=dict(depths=list(depths),mode=mode,missing=missing,completed=len(records),orders=paths,stalled=stalled,local_prefix_visits=visits,initial_agents=len(u.agents),final_agents=len(v.agents),peak=peak,rewrites=v.tick,births=v.next_id-u.next_id,consumed=2*v.tick,records=records)
    assert out['initial_agents']+out['births']-out['consumed']==out['final_agents']
    if not stalled:assert set(v.agents)=={c,r} and loop(v,c) and loop(v,r) and not v.active_pairs()
    if trace:out.update(initial=initial,trace=log,terminal=v.state())
    return out
