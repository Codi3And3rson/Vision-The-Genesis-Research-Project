"""G090 protected resource output: one reusable interface *format*, fixed docks.
An accessible P leaf has adapter delta, gamma relay, delta receiver and two
passive delta anchors. Native receiver activation must see a complete carrier.
All P leaves (including hidden ones) are installed identically at initialization.
"""
from g090_selection import *
P='P'

def build_probes(t,capacity=None,fuel=None):
    u=Universe(capacity=100000,fuel=100000);seed=u.new_agent('gamma');u.connect((seed,1),(seed,2));labs={seed:('seed','')};res={};probes={}
    def rec(x,p):
        if x==F:return None
        if x==P:
            a,j,r,l,m=[u.new_agent(s) for s in ('delta','gamma','delta','delta','delta')]
            for i,k in zip((a,j,r,l,m),('resource','relay','receiver','role_anchor','receipt_anchor')):labs[i]=(k,p)
            for k,i in zip(('','j','r','l','m'),(a,j,r,l,m)):res[p+k]=i
            for x,y in [((a,1),(j,0)),((a,2),(j,1)),((j,2),(r,0)),((r,1),(l,1)),((r,2),(m,1))]:u.connect(x,y)
            probes[p]=(a,j,r,l,m);return a
        s='epsilon' if x==E else {'D':'delta','G':'gamma'}[x[0]];a=u.new_agent(s);labs[a]=('resource',p);res[p]=a
        children=[] if x==E else [(1,x[1]),(2,x[2])] if x[0]=='D' else [(x[2],x[1])]
        for k,y in children:
            b=rec(y,p+str(k))
            if b is not None:u.connect((a,k),(b,0))
        return a
    b=rec(t,'')
    if b is not None:u.connect((seed,0),(b,0))
    n=len(u.agents);u.capacity=capacity if capacity is not None else 4*n+4;u.fuel=fuel if fuel is not None else 4*n+4;u.validate();return u,labs,res,probes

def audit_probes(t,limit=100000,literal=False,control=None,trace=False):
    u,labs,res,probes=build_probes(t);obs=observer(t,u,res);model,leaves,roots,used,hidden,*_=obs;active={p:q for p,q in probes.items() if p in leaves};free=leaves-set(active);used=set(used)|set(active)
    if control=='bypass':
        # Pre-initialization remove adapter+relay; connect carrier source directly to receiver.
        # Label lineage expectations deliberately remain unchanged except enable check.
        for p,(a,j,r,l,m) in active.items():
            peer=u.wires.get((a,0));
            for v in (a,j):
                for k in range(3):
                    w=u.wires.pop((v,k),None)
                    if w is not None:u.wires.pop(w)
                del u.agents[v];del labs[v]
            if peer:u.connect(peer,(r,0))
        used-=set(active)
    # Independently derived event DAG for the accessible output interfaces.
    model=dict(model)
    for p in active:
        use=('use',p);clean=('cleanup',p);relay=('relay',p);receive=('receive',p)
        model[use]=frozenset((('use',p[:-1]),) if p else ())
        model[clean]=frozenset((use,('cleanup',p[:-1])) if p else (use,))
        model[relay]=frozenset((use,));model[receive]=frozenset((clean,relay));model[('receipt_cleanup',p)]=frozenset((receive,))
    def check_events(l,pairs):
        live=set(l.values());done=set()
        for kind,p in model:
            if kind=='use':finished=('resource',p) not in live
            elif kind=='cleanup':finished=('resource',p) not in live and ('clean1',p) not in live and ('erase1',p) not in live
            elif kind=='relay':finished=('relay',p) not in live
            elif kind=='receive':finished=('receiver',p) not in live
            else:finished=('receiver',p) not in live and ('receipt_clean1',p) not in live
            if finished:done.add((kind,p))
        expected={e for e,deps in model.items() if e not in done and deps<=done};actual=set()
        for q in pairs:
            labels=[l[i] for i in q];kinds={k for k,p in labels};p=labels[0][1]
            assert all(z[1]==p for z in labels)
            kind='use' if 'resource' in kinds else 'relay' if 'relay' in kinds else 'receive' if 'receiver' in kinds else 'receipt_cleanup' if 'receipt_clean1' in kinds else 'cleanup'
            e=(kind,p);assert e not in actual;actual.add(e)
        assert actual==expected,(actual,expected)
    initial=u.state();memo={};states=0;peak=len(u.agents);bad_example=None;good_example=None;counts=Counter()
    def step(v,l,p):
        x,y=p;lx,ly=l[x],l[y];kind={lx[0],ly[0]};path=lx[1];start=v.next_id
        if kind=={'relay','probe_signal'} or kind=={'receiver','probe_carrier'} or ('resource' in kind and path in active and v.agents[x]!=v.agents[y]) or (control=='bypass' and 'receiver' in kind):
            w=Universe.from_state(v.state());w.rewrite(*p);m={i:k for i,k in l.items() if i in w.agents}
            if 'resource' in kind:
                assert lx[1]==ly[1] and kind in ({'resource','seed'},{'resource','carrier'})
                m.update({start:('clean1',path),start+1:('clean2',path),start+2:('probe_signal',path),start+3:('probe_carrier',path)})
            elif 'receiver' in kind:
                assert lx[1]==ly[1];m.update({start:('receipt_clean1',path),start+1:('receipt_clean2',path),start+2:('role',path),start+3:('receipt',path)})
            return w,m
        if kind=={'receipt_clean1','receipt_clean2'}:
            assert lx[1]==ly[1];w=Universe.from_state(v.state());w.rewrite(*p);return w,{i:k for i,k in l.items() if i in w.agents}
        return advance(v,l,p,used)
    def terminal(v,l):
        if not protected_ok(v,obs,True) or (control is None and v.tick!=len(model)):return False
        expected={('role',p) for p in active}|{('receipt',p) for p in active}|{('role_anchor',p) for p in active}|{('receipt_anchor',p) for p in active};seen=set();free_seen=set()
        for i,s in v.agents.items():
            if i in hidden:continue
            typ,p=l[i]
            if typ in ('seed','carrier'):
                if p not in free or p in free_seen or s!='gamma' or v.wires.get((i,1))!=(i,2) or (i,0) in v.wires:return False
                free_seen.add(p);continue
            if (typ,p) not in expected:return False
            seen.add((typ,p))
            if typ in ('role','receipt'):
                anchor=active[p][3 if typ=='role' else 4]
                if s!='gamma' or v.wires.get((i,1))!=(i,2) or v.wires.get((i,0))!=(anchor,1):return False
            else:
                if s!='delta' or (i,0) in v.wires or (i,2) in v.wires:return False
        return seen==expected and free_seen==free
    def visit(v,l,history):
        nonlocal states,peak,bad_example,good_example
        k=key(v,l)
        if not literal and k in memo:return memo[k]
        if states>=limit:return (0,0,0,1)
        states+=1;peak=max(peak,len(v.agents));pairs=v.active_pairs();out=[0,0,0,0]
        violation=None
        if not protected_ok(v,obs):violation='protected_payload_changed'
        for p,(a,j,r,_,_) in active.items():
            for q in pairs:
                if r in q:
                    g=next(i for i in q if i!=r)
                    if v.agents[g]!='gamma' or v.wires.get((g,1))!=(g,2) or (control!='bypass' and (l[g]!=('probe_carrier',p) or a in v.agents or j in v.agents)):
                        violation='premature_or_wrong_receiver';break
        if violation:
            out[1]=1
            if bad_example is None:bad_example=dict(reason=violation,pairs=history,enabled=pairs,state=v.state())
        elif not pairs:
            if control is None:check_events(l,pairs)
            ok=terminal(v,l);out[0 if ok else 2]=1
            if ok and good_example is None:good_example=history
        else:
            if control is None:check_events(l,pairs)
            for q in pairs:
                try:w,m=step(v,l,q)
                except RuntimeError:out[3]+=1;continue
                for i,n in enumerate(visit(w,m,history+[q])):out[i]+=n
        if not literal:memo[k]=tuple(out)
        return tuple(out)
    good,bad,wrong,bounded=visit(u,labs,[])
    result=dict(tree=t,control=control,active_docks=len(active),hidden_docks=len(probes)-len(active),protected_agents=len(hidden),free_survivors=len(free),orders=good,unsafe=bad,wrong=wrong,bounded=bounded,states=states,peak=peak,initial_agents=len(u.agents),counterexample=bad_example)
    if control is None:result['poset_orders']=count_orders(model)
    if good_example is not None and trace:
        v=Universe.from_state(initial);log=[]
        for p in good_example:log.append(native_step(v,p))
        result.update(initial=initial,trace=log,terminal=v.state(),final_agents=len(v.agents),rewrites=v.tick,births=v.next_id-initial['next_id'],consumed=2*v.tick)
    return result
