"""G089: generic connected resource trees; all runtime mutations are native rewrites."""
from functools import lru_cache
from collections import Counter
from math import factorial
from random import Random
from genesis_kernel import Universe, ARITY, digest
from g064_recurrence import native_step

# A resource is D(left,right), or F (free), E (epsilon), G (bare gamma).
LEAVES=('F','E','G')
@lru_cache(None)
def shapes(n):
    if not n:return ('F',)
    return tuple(('D',l,r) for i in range(n) for l in shapes(i) for r in shapes(n-1-i))

def fill(t, vals):
    it=iter(vals)
    def rec(x):return ('D',rec(x[1]),rec(x[2])) if isinstance(x,tuple) else next(it)
    return rec(t)

def stats(t):
    if not isinstance(t,tuple):return Counter({t:1})
    return Counter(D=1)+stats(t[1])+stats(t[2])

def build(t, connected=True, capacity=None, fuel=None, docks=False):
    c=stats(t);n=c['D']+c['E']+c['G']+1+(c['F'] if docks else 0)
    u=Universe(capacity=capacity if capacity is not None else 4*n+4,fuel=fuel if fuel is not None else 4*n+4)
    core=u.new_agent('gamma');u.connect((core,1),(core,2));labels={core:('seed','')};anchors={}
    def rec(x,path):
        if x=='F':
            if not docks:return None
            a=u.new_agent('delta');labels[a]=('dock',path);anchors[path]=a;return (a,1)
        a=u.new_agent('delta' if isinstance(x,tuple) else {'E':'epsilon','G':'gamma'}[x]);labels[a]=('resource',path)
        if isinstance(x,tuple):
            for i,y in enumerate(x[1:],1):
                b=rec(y,path+str(i))
                if b is not None:u.connect((a,i),b)
        return (a,0)
    root=rec(t,'')
    if connected and root is not None:u.connect((core,0),root)
    u.validate();return u,labels,anchors

def key(u,labels):
    # Stable event identities quotient only renamings of newborn IDs.
    return (tuple(sorted((labels[a],s) for a,s in u.agents.items())),tuple(sorted(tuple(sorted(((labels[a],p),(labels[b],q)))) for (a,p),(b,q) in u.wires.items() if (a,p)<(b,q))),u.fuel)

def advance(u,labels,p):
    a,b=p;la,lb=labels[a],labels[b];sa,sb=u.agents[a],u.agents[b];start=u.next_id
    v=Universe.from_state(u.state());v.rewrite(*p);new={i:x for i,x in labels.items() if i in v.agents}
    if {sa,sb}=={'gamma','delta'}:
        g,d=(a,b) if sa=='gamma' else (b,a)
        assert labels[g][0] in ('seed','carrier') and labels[d][0]=='resource' and labels[g][1]==labels[d][1],(la,lb)
        path=labels[d][1]
        new.update({start:('clean1',path),start+1:('clean2',path),start+2:('carrier',path+'1'),start+3:('carrier',path+'2')})
    elif {sa,sb}=={'gamma','epsilon'}:
        g,e=(a,b) if sa=='gamma' else (b,a)
        assert labels[g][0] in ('seed','carrier') and labels[e]==('resource',labels[g][1])
        path=labels[g][1];new.update({start:('erase1',path),start+1:('erase2',path)})
    elif sa==sb=='delta':assert {la[0],lb[0]}=={'clean1','clean2'} and la[1]==lb[1]
    elif sa==sb=='gamma':assert {la[0],lb[0]} in ({'seed','resource'},{'carrier','resource'}) and la[1]==lb[1]
    elif sa==sb=='epsilon':assert {la[0],lb[0]}=={'erase1','erase2'} and la[1]==lb[1]
    else:raise AssertionError((la,lb,sa,sb))
    assert len(set(new.values()))==len(new) and set(new)==set(v.agents)
    return v,new

def free_paths(t,path=''):
    if isinstance(t,tuple):return free_paths(t[1],path+'1')+free_paths(t[2],path+'2')
    return [path] if t=='F' else []

def terminal_ok(u,labels,t,anchors):
    expected=set(free_paths(t));seen=set()
    for a,s in u.agents.items():
        typ,path=labels[a]
        if typ=='dock':
            if anchors.get(path)!=a or s!='delta' or u.wires.get((a,0)) is not None or u.wires.get((a,2)) is not None:return False
            continue
        if typ not in ('seed','carrier') or s!='gamma' or path not in expected or path in seen:return False
        if u.wires.get((a,1))!=(a,2) or u.wires.get((a,0))!=((anchors[path],1) if path in anchors else None):return False
        seen.add(path)
    return seen==expected and len(u.agents)==len(expected)+len(anchors) and not u.active_pairs()

def audit(t,docks=False,capacity=None,fuel=None,limit=200000,literal=False):
    u,labels,anchors=build(t,capacity=capacity,fuel=fuel,docks=docks);model=event_model(t);memo={};nodes=0;peak=len(u.agents);bounds=Counter();early=set();c=stats(t);expected=2*c['D']+2*c['E']+c['G']
    def visit(v,labs):
        nonlocal nodes,peak
        k=key(v,labs)
        if not literal and k in memo:return memo[k]
        if nodes>=limit:bounds['node']+=1;return (0,0,1)
        nodes+=1;peak=max(peak,len(v.agents));pairs=v.active_pairs();out=[0,0,0]
        assert_events(model,labs,pairs)
        if not pairs:out[0 if terminal_ok(v,labs,t,anchors) and v.tick==expected else 1]=1
        else:
            for p in pairs:
                ga=next((a for a in p if labs[a][0] in ('seed','carrier')),None)
                if ga is not None and v.wires.get((ga,1))!=(ga,2):early.add((labs[ga][1],v.tick))
                try:w,ls=advance(v,labs,p)
                except RuntimeError:bounds['resource']+=1;out[2]+=1;continue
                r=visit(w,ls)
                for i,x in enumerate(r):out[i]+=x
        if not literal:memo[k]=tuple(out)
        return tuple(out)
    good,bad,bounded=visit(u,labels)
    return dict(tree=t,docks=docks,initial=len(u.agents),expected_loops=c['F'],rewrites=expected,terminal_orders=good,incorrect=bad,bounded_orders=bounded,bound_events=dict(bounds),states=nodes,peak=peak,early_activation_contexts=len(early))

def event_model(t):
    """Finite event DAG, independently derived from the resource grammar."""
    model={}
    def walk(x,p='',parent=None):
        if x=='F':return
        event=('use',p);model[event]=frozenset(() if parent is None else (('use',parent),))
        if isinstance(x,tuple) or x=='E':
            model[('cleanup',p)]=frozenset((event,) if parent is None else (event,('cleanup',parent)))
        if isinstance(x,tuple):
            walk(x[1],p+'1',p);walk(x[2],p+'2',p)
    walk(t);return model

def assert_events(model,labels,pairs):
    live=set(labels.values());done=set()
    for typ,p in model:
        if ('resource',p) not in live:
            if typ=='use' or (('clean1',p) not in live and ('erase1',p) not in live):done.add((typ,p))
    expected={e for e,deps in model.items() if e not in done and deps<=done}
    actual=set()
    for pair in pairs:
        labs=[labels[a] for a in pair]
        resource=next((x for x in labs if x[0]=='resource'),None)
        e=('use',resource[1]) if resource else ('cleanup',labs[0][1])
        assert e not in actual
        actual.add(e)
    assert actual==expected,(actual,expected,done)

def delta_orders(t):
    """Count linear extensions of the independently derived event DAG (all tree types)."""
    model=event_model(t);events=list(model);ids={e:i for i,e in enumerate(events)}
    pre=[sum(1<<ids[x] for x in model[e]) for e in events];full=(1<<len(events))-1
    @lru_cache(None)
    def count(done):
        if done==full:return 1
        return sum(count(done|(1<<i)) for i,m in enumerate(pre) if not done&(1<<i) and done&m==m)
    return count(0)

def schedule(t,mode='cleanup_first',seed=89,docks=False,trace=False):
    u,labs,anchors=build(t,docks=docks);model=event_model(t);initial=u.state();r=Random(seed);peak=len(u.agents);counts=Counter();early=0;log=[];births=0;consumed=0
    while u.active_pairs():
        ps=u.active_pairs();assert_events(model,labs,ps)
        cleanup=lambda p: all(labs[x][0].startswith('clean') for x in p)
        p=r.choice(ps) if mode=='random' else min(ps,key=lambda p:((not cleanup(p)) if mode=='cleanup_first' else cleanup(p),p))
        ga=next((a for a in p if labs[a][0] in ('seed','carrier')),None)
        if ga is not None and u.wires.get((ga,1))!=(ga,2):early+=1
        v,ls=advance(u,labs,p);rule='-'.join(sorted(u.agents[a] for a in p));born=v.next_id-u.next_id
        if trace:
            ev=native_step(u,p);assert u.state()==v.state();log.append(ev)
        births+=born;consumed+=2;u,labs=v,ls;counts[rule]+=1;peak=max(peak,len(u.agents))
    assert terminal_ok(u,labs,t,anchors)
    return dict(mode=mode,seed=seed,initial_agents=len(initial['agents']),final_agents=len(u.agents),peak=peak,rewrites=u.tick,rules=dict(counts),births=births,consumed=consumed,early_activations=early,final_labels=sorted(labs.values()),**(dict(initial=initial,trace=log,terminal=u.state()) if trace else {}))

def random_tree(n,r,mixed=False):
    if not n:return r.choice(LEAVES) if mixed else 'F'
    i=r.randrange(n);return ('D',random_tree(i,r,mixed),random_tree(n-1-i,r,mixed))

def balanced(depth):return 'F' if not depth else ('D',balanced(depth-1),balanced(depth-1))

def components(u):
    unseen=set(u.agents);parts=[]
    while unseen:
        todo=[min(unseen)];part=set(todo)
        for a in todo:
            for p in range(ARITY[u.agents[a]]+1):
                b=u.wires.get((a,p))
                if b and b[0] not in part:part.add(b[0]);todo.append(b[0])
        unseen-=part;parts.append(part)
    return parts

def isolation_trials(n=200,seed=8903):
    r=Random(seed);counts=Counter();examples=[]
    for i in range(n):
        u=Universe(capacity=80,fuel=40)
        # Two or three independent random port graphs. Some start active, others dormant.
        for j in range(r.randint(2,3)):
            ids=[u.new_agent(r.choice(tuple(ARITY))) for _ in range(r.randint(2,7))]
            ports=[(a,p) for a in ids for p in range(ARITY[u.agents[a]]+1)];r.shuffle(ports)
            for a,b in zip(ports[::2],ports[1::2]):u.connect(a,b)
        labels={a:j for j,part in enumerate(components(u)) for a in part};counts['initial_components']+=len(set(labels.values()))
        for _ in range(30):
            ps=u.active_pairs()
            if not ps:break
            p=r.choice(ps);assert labels[p[0]]==labels[p[1]];tag=labels[p[0]];start=u.next_id
            try:rule=u.rewrite(*p)
            except RuntimeError:counts['bounded_runs']+=1;break
            for a in p:del labels[a]
            for a in range(start,u.next_id):labels[a]=tag
            assert all(labels[a]==labels[b] for (a,_),(b,_) in u.wires.items())
            assert all(len({labels[a] for a in part})==1 for part in components(u));counts['rewrites']+=1;counts[rule]+=1
    return dict(counts)
