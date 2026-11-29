"""G090: type-sensitive resource traversal; observers never edit runtime graphs.
D(l,r) branches, G(payload) shields its payload on aux1 (aux2 free),
E erases, F is a free port. Protected payload may itself be any dormant tree.
"""
from collections import Counter
from functools import lru_cache
from random import Random
from genesis_kernel import Universe, digest
from g064_recurrence import native_step
from g089_metabolism import key
F='F'; E='E'
def D(l=F,r=F):return ('D',l,r)
def G(p=F,side=1):return ('G',p,side)

def prediction(t,path=''):
    """Independent grammar semantics: traversed events, free leaves, protected roots."""
    ev={}; leaves=set(); protected=set(); used=set()
    def go(x,p,parent):
        if x in (F,'P'):leaves.add(p);return
        used.add(p); e=('use',p);ev[e]=frozenset(() if parent is None else (('use',parent),))
        if x==E or x[0]=='D':ev[('cleanup',p)]=frozenset((e,) if parent is None else (e,('cleanup',parent)))
        if x!=E and x[0]=='D':
            go(x[1],p+'1',p);go(x[2],p+'2',p)
        elif x!=E and x[0]=='G' and x[1]!=F:protected.add(p+str(x[2]))
    go(t,path,None)
    return ev,leaves,protected,used

def build(t,capacity=None,fuel=None,connected=True):
    u=Universe(capacity=100000,fuel=100000);a=u.new_agent('gamma');u.connect((a,1),(a,2));labels={a:('seed','')};resources={}
    def rec(x,p):
        if x==F:return None
        s='epsilon' if x==E else {'D':'delta','G':'gamma'}[x[0]]
        a=u.new_agent(s);labels[a]=('resource',p);resources[p]=a
        children=[] if x==E else [(1,x[1]),(2,x[2])] if x[0]=='D' else [(x[2],x[1])]
        for k,y in children:
            b=rec(y,p+str(k))
            if b is not None:u.connect((a,k),(b,0))
        return a
    b=rec(t,'')
    if b is not None and connected:u.connect((a,0),(b,0))
    n=len(u.agents);u.capacity=capacity if capacity is not None else 4*n+4;u.fuel=fuel if fuel is not None else 4*n+4;u.validate()
    return u,labels,resources

def observer(t,u,resources):
    model,leaves,roots,used=prediction(t)
    hidden={a for p,a in resources.items() if any(p.startswith(r) for r in roots)}
    internal={p:q for p,q in u.wires.items() if p[0] in hidden and q[0] in hidden}
    hidden_symbols={a:u.agents[a] for a in hidden}
    rootids={resources[r] for r in roots}
    return model,leaves,roots,used,hidden,internal,hidden_symbols,rootids

def protected_ok(u,obs,terminal=False):
    _,_,_,_,hidden,internal,syms,rootids=obs
    if any(u.agents.get(a)!=s for a,s in syms.items()):return False
    for a in hidden:
        for p in range(1 if u.agents[a]=='epsilon' else 3):
            x=(a,p); y=u.wires.get(x)
            if x in internal:
                if y!=internal[x]:return False
            elif a in rootids and p==0 and not terminal:
                if y and (y[1]==0 or y[0] in hidden):return False
            elif y is not None:return False
    return True

def advance(u,labels,p,used):
    a,b=p;la,lb=labels[a],labels[b];sa,sb=u.agents[a],u.agents[b];start=u.next_id
    v=Universe.from_state(u.state());v.rewrite(*p);new={i:x for i,x in labels.items() if i in v.agents}
    if {sa,sb}=={'gamma','delta'}:
        g,d=(a,b) if sa=='gamma' else (b,a);path=labels[d][1]
        assert labels[g][0] in ('seed','carrier') and labels[g][1]==path and labels[d][0]=='resource' and path in used
        new.update({start:('clean1',path),start+1:('clean2',path),start+2:('carrier',path+'1'),start+3:('carrier',path+'2')})
    elif {sa,sb}=={'gamma','epsilon'}:
        g,e=(a,b) if sa=='gamma' else (b,a);path=labels[e][1]
        assert labels[g][0] in ('seed','carrier') and labels[g][1]==path and labels[e][0]=='resource' and path in used
        new.update({start:('erase1',path),start+1:('erase2',path)})
    elif sa==sb=='gamma':
        assert {la[0],lb[0]} in ({'seed','resource'},{'carrier','resource'}) and la[1]==lb[1] and la[1] in used
    elif sa==sb=='delta':assert {la[0],lb[0]}=={'clean1','clean2'} and la[1]==lb[1]
    elif sa==sb=='epsilon':assert {la[0],lb[0]}=={'erase1','erase2'} and la[1]==lb[1]
    else:raise AssertionError((la,lb,sa,sb))
    assert set(new)==set(v.agents) and len(set(new.values()))==len(new)
    return v,new

def event_check(model,labs,pairs):
    live=set(labs.values());done=set()
    for e in model:
        typ,p=e
        if ('resource',p) not in live and (typ=='use' or (('clean1',p) not in live and ('erase1',p) not in live)):done.add(e)
    expected={e for e,dep in model.items() if e not in done and dep<=done}; actual=set()
    for a,b in pairs:
        l=[labs[a],labs[b]];r=next((x for x in l if x[0]=='resource'),None)
        e=('use',r[1]) if r else ('cleanup',l[0][1]);assert e not in actual;actual.add(e)
    assert expected==actual,(expected,actual)

def terminal_ok(v,labs,obs):
    model,leaves,_,_,hidden,*_=obs
    if v.active_pairs() or v.tick!=len(model) or not protected_ok(v,obs,True):return False
    seen=set()
    for a,s in v.agents.items():
        if a in hidden:continue
        typ,p=labs[a]
        if typ not in ('seed','carrier') or s!='gamma' or p not in leaves or p in seen:return False
        if v.wires.get((a,1))!=(a,2) or (a,0) in v.wires:return False
        seen.add(p)
    return seen==leaves

def count_orders(model):
    es=list(model);idx={e:i for i,e in enumerate(es)};pre=[sum(1<<idx[d] for d in model[e]) for e in es];full=(1<<len(es))-1
    @lru_cache(None)
    def count(mask):
        if mask==full:return 1
        return sum(count(mask|1<<i) for i,m in enumerate(pre) if not mask&(1<<i) and m&mask==m)
    return count(0)

def audit(t,capacity=None,fuel=None,limit=100000,literal=False):
    u,labs,res=build(t,capacity,fuel);obs=observer(t,u,res);model,leaves,roots,used,hidden,*_=obs
    memo={};states=0;peak=len(u.agents);early=set();bounds=Counter()
    def visit(v,l):
        nonlocal states,peak
        k=key(v,l)
        if not literal and k in memo:return memo[k]
        if states>=limit:bounds['nodes']+=1;return (0,0,1)
        states+=1;peak=max(peak,len(v.agents));pairs=v.active_pairs();out=[0,0,0]
        if not protected_ok(v,obs):out[1]=1
        else:
            event_check(model,l,pairs)
            if not pairs:out[0 if terminal_ok(v,l,obs) else 1]=1
            else:
                for p in pairs:
                    a=next((a for a in p if l[a][0] in ('seed','carrier')),None)
                    if a is not None and v.wires.get((a,1))!=(a,2):early.add((l[a][1],v.tick))
                    try:w,m=advance(v,l,p,used)
                    except RuntimeError:bounds['resource']+=1;out[2]+=1;continue
                    for i,n in enumerate(visit(w,m)):out[i]+=n
        if not literal:memo[k]=tuple(out)
        return tuple(out)
    good,bad,bounded=visit(u,labs)
    return dict(tree=t,initial=len(u.agents),used=len(used),protected_agents=len(hidden),protected_branches=len(roots),survivors=len(leaves),rewrites=len(model),orders=good,rejected=bad,bounded=bounded,states=states,peak=peak,early_contexts=len(early),bounds=dict(bounds))

def run(t,seed=0,mode='random',trace=False):
    u,labs,res=build(t);obs=observer(t,u,res);model,leaves,roots,used,hidden,*_=obs;r=Random(seed);initial=u.state();log=[];peak=len(u.agents);births=0;early=0
    while u.active_pairs():
        assert protected_ok(u,obs);ps=u.active_pairs();event_check(model,labs,ps)
        p=r.choice(ps) if mode=='random' else min(ps,key=lambda p:((not all(labs[a][0].startswith(('clean','erase')) for a in p)) if mode=='cleanup_first' else all(labs[a][0].startswith(('clean','erase')) for a in p),p))
        a=next((a for a in p if labs[a][0] in ('seed','carrier')),None)
        early+=int(a is not None and u.wires.get((a,1))!=(a,2));v,l=advance(u,labs,p,used);births+=v.next_id-u.next_id
        if trace:log.append(native_step(u,p));assert u.state()==v.state()
        u,labs=v,l;peak=max(peak,len(u.agents))
    assert terminal_ok(u,labs,obs)
    return dict(initial_agents=len(initial['agents']),final_agents=len(u.agents),survivors=len(leaves),protected_agents=len(hidden),protected_branches=len(roots),used=len(used),rewrites=u.tick,births=births,consumed=2*u.tick,peak=peak,early_activations=early,seed=seed,mode=mode,**(dict(initial=initial,trace=log,terminal=u.state(),protected_ids=sorted(hidden)) if trace else {}))
