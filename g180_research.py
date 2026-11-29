"""Host quotation and decoding, native transmission, interface resource bounds."""
import json,random,collections
from genesis_kernel import Universe,ARITY
from g064_recurrence import rooted,mapping,matchings
from g179_copy import shapes,payload

def read(n):
    with open(n) as f:return json.load(f)
def norm(x):return json.loads(json.dumps(x))
def free(u):return [(a,p) for a,s in u.agents.items() for p in range(ARITY[s]+1) if (a,p) not in u.wires]
def quote(u):
    assert u.agents and not free(u) and set(u.agents.values())<={'gamma','delta'}
    code=min(rooted(u,r)[0] for r in u.agents if len(rooted(u,r)[1])==len(u.agents))
    v=Universe(capacity=10000,fuel=1000000);tips={};prev=None
    def g():return v.new_agent('gamma')
    def e():return v.new_agent('epsilon')
    def link(a,p,b):v.connect((a,p),(b,0))
    for i,row in enumerate(code):
        s,r,t,w=[g() for _ in range(4)]
        if prev is None:root=s
        else:link(prev,2,s)
        prev=s;link(s,1,r);link(r,2,t);link(t,2,w)
        m=e() if row[0]=='gamma' else g();link(r,1,m)
        if row[0]=='delta':v.connect((m,1),(m,2))
        tips[i,0]=(t,1);tips[i,1]=(w,1);tips[i,2]=(w,2)
    link(prev,2,e())
    for i,row in enumerate(code):
        for p,b in enumerate(row[1:]):
            if (i,p)<b:v.connect(tips[i,p],tips[b])
    v.validate();assert free(v)==[(root,0)] and not v.active_pairs()
    return v,root

def decode(v,root):
    assert (root,0) not in v.wires
    used=set();tips={};types=[]
    def take(a,s):
        assert a not in used and v.agents[a]==s;used.add(a)
    def child(a,p):
        b,q=v.wires[a,p];assert q==0;return b
    a=root
    while v.agents[a]=='gamma':
        take(a,'gamma');r=child(a,1);take(r,'gamma');m=child(r,1)
        if v.agents[m]=='epsilon':take(m,'epsilon');types.append('gamma')
        else:
            take(m,'gamma');assert v.wires[m,1]==(m,2);types.append('delta')
        t=child(r,2);take(t,'gamma');w=child(t,2);take(w,'gamma');i=len(types)-1
        tips[t,1]=(i,0);tips[w,1]=(i,1);tips[w,2]=(i,2);a=child(a,2)
    take(a,'epsilon');assert types and set(rooted(v,root)[1])==used
    u=Universe(capacity=10000,fuel=1000000);ids=[u.new_agent(s) for s in types]
    for p,(i,j) in tips.items():
        q=v.wires[p];k,l=tips[q]
        if p<q:u.connect((ids[i],j),(ids[k],l))
    assert not free(u) and len(rooted(u,ids[0])[1])==len(ids)
    x,r=quote(u);assert rooted(x,r)[0]==rooted(v,root)[0]
    return u

def copy_net(v,root,depth,policy,seed,controller='delta'):
    v=Universe.from_state(v.state());old=set(v.agents);code=rooted(v,root)[0];rng=random.Random(seed)
    def tree(d):
        x=v.new_agent(controller)
        if d>1:
            for i in (1,2):v.connect((x,i),(tree(d-1),0))
        return x
    c=tree(depth);v.connect((root,0),(c,0));initial=v.state();trace=[];counts=collections.Counter();peak=len(v.agents)
    for _ in range(100000):
        ps=v.active_pairs()
        if not ps:break
        p=ps[0] if policy=='min' else ps[-1] if policy=='max' else rng.choice(ps)
        counts[v.rewrite(*p)]+=1;trace.append(p);peak=max(peak,len(v.agents))
    else:raise AssertionError('copy step cap')
    roots=[a for a,p in free(v)];assert all(p==0 for a,p in free(v));assert not old&set(v.agents)
    return v,roots,dict(initial=initial,trace=trace,final=v.state(),rules=dict(counts),peak=peak,payload_code=code)

def continuation(original,decoded,trace):
    a=Universe.from_state(original.state());b=Universe.from_state(decoded.state());m=mapping(a,b);assert m
    old=set(b.agents);lo=hi=len(b.agents)
    for p in trace:
        q=tuple(m[x] for x in p);sa=a.next_id;sb=b.next_id;assert a.rewrite(*p)==b.rewrite(*q)
        for x in p:m.pop(x)
        m.update(zip(range(sa,a.next_id),range(sb,b.next_id)))
        lo=min(lo,len(b.agents));hi=max(hi,len(b.agents))
        assert {((m[x],i),(m[y],j)) for (x,i),(y,j) in a.wires.items()}==set(b.wires.items())
        assert all(a.agents[x]==b.agents[y] for x,y in m.items())
    assert not old&set(b.agents) and mapping(a,b)
    return dict(steps=len(trace),range=[lo,hi],final=b.state())

def hereditary():
    rows=[];stats=collections.Counter();seed=180001
    for item in read('g174_daughters.json')['rows']:
        u=Universe.from_state(item['root']);v,r=quote(u);assert mapping(u,decode(v,r))
        rel=u.state();ids={a:1000+7*i for i,a in enumerate(reversed(sorted(u.agents)))}
        rel['agents']=[[ids[a],s] for a,s in rel['agents']];rel['wires']=[[[ids[a],p],[ids[b],q]] for (a,p),(b,q) in rel['wires']];rel['next_id']=max(ids.values())+1
        vv,rr=quote(Universe.from_state(rel));assert rooted(v,r)[0]==rooted(vv,rr)[0]
        n=len(u.agents);d=sum(s=='delta' for s in u.agents.values());g=4*n+d;e=n-d+1;f=3*n//2+d
        assert len(v.agents)==5*n+1 and collections.Counter(v.agents.values())=={'gamma':g,'epsilon':e}
        for depth in (1,2,3):
            for policy in ('min','max','random'):
                w,rs,cert=copy_net(v,r,depth,policy,seed);seed+=1;assert len(rs)==2**depth
                seen=set();ends=[]
                for x in rs:
                    c,o=rooted(w,x);assert c==rooted(v,r)[0] and not seen.intersection(o);seen.update(o)
                    z=decode(w,x);assert mapping(u,z)
                    out=continuation(u,z,item['trace']);assert item['inherited_bounds'][0]<=out['range'][0]<=out['range'][1]<=item['inherited_bounds'][1];ends.append(out)
                assert seen==set(w.agents);factor=2**depth-1;assert cert['rules']=={'gamma-delta':factor*g,'delta-epsilon':factor*e,'delta-delta':factor*f}
                stats.update(trials=1,copies=len(rs),copy_steps=len(cert['trace']),continuation_steps=sum(x['steps'] for x in ends))
                rows.append(dict(label=item['label'],depth=depth,policy=policy,seed=seed-1,payload_agents=len(v.agents),gamma=g,epsilon=e,feedback=f,copies=len(rs),steps=len(cert['trace']),peak=cert['peak'],continuations=ends,certificate=cert if policy=='random' else None))
    return dict(stats=dict(stats),rows=rows)

def verify_cover(u,r,w,rs):
    """Check exact two-sheet projection, including index-preserving cross-feedback."""
    sheets=[{},{}];tree_edges=set()
    def walk(a,b,k):
        assert a not in sheets[k] and b not in sheets[k].values() and u.agents[a]==w.agents[b]
        sheets[k][a]=b
        for p in range(1,ARITY[u.agents[a]]+1):
            x,q=u.wires[a,p]
            if q==0:
                y,t=w.wires[b,p];assert t==0;tree_edges.add(tuple(sorted(((a,p),(x,q)))));walk(x,y,k)
    for k,root in enumerate(rs):walk(r,root,k)
    assert all(set(m)==set(u.agents) for m in sheets) and set(sheets[0].values()).isdisjoint(sheets[1].values())
    assert set(sheets[0].values())|set(sheets[1].values())==set(w.agents)
    for a,p in u.wires:
        b,q=u.wires[a,p];swap=int(tuple(sorted(((a,p),(b,q)))) not in tree_edges)
        for k in (0,1):assert w.wires[sheets[k][a],p]==(sheets[k^swap][b],q)

def dual():
    rng=random.Random(180002);stats=collections.Counter();rows=[]
    for n in range(5):
        for t in shapes(n):
            for pairs in (matchings(list(range(n+1)),True) if n else [()]):
                u,r=payload(t,pairs);u.agents={a:('delta' if s=='gamma' else s) for a,s in u.agents.items()};u.validate()
                w,rs,cert=copy_net(u,r,1,'random',rng.randrange(10**8),'gamma');assert len(rs)==2
                verify_cover(u,r,w,rs);code=rooted(u,r)[0];c,o=rooted(w,rs[0]);f=len(pairs);e=sum(s=='epsilon' for s in u.agents.values())
                assert len(cert['trace'])==n+e+f
                if not f:assert c==code and rooted(w,rs[1])[0]==code and len(o)*2==len(w.agents)
                else:assert set(o)==set(w.agents) and len(w.agents)==2*len(u.agents)
                stats.update(trials=1,steps=len(cert['trace']),exact_two_copies=int(not f),connected_double_covers=int(bool(f)))
                if n==2 and len(rows)<12:rows.append(dict(feedback=f,certificate=cert))
    # A genuinely open single delta controller cannot become two separated open controllers.
    u=Universe();r=u.new_agent('delta');c=u.new_agent('gamma');u.connect((r,0),(c,0));initial=u.state();u.rewrite(r,c)
    assert len(u.agents)==4 and len(rooted(u,min(u.agents))[1])==4 and len(free(u))==4
    return dict(stats=dict(stats),examples=rows,open_controller=dict(initial=initial,trace=[(r,c)],final=u.state()))

def interface_audit():
    rng=random.Random(180003);counts=collections.Counter();changes=collections.Counter()
    for i,s in enumerate(ARITY):
        for t in list(ARITY)[i:]:
            for _ in range(500):
                u=Universe();a=u.new_agent(s);b=u.new_agent(t);u.connect((a,0),(b,0))
                for _ in range(rng.randrange(5)):u.new_agent(rng.choice(list(ARITY)))
                ports=free(u);rng.shuffle(ports)
                for j in range(0,2*rng.randrange(len(ports)//2+1),2):u.connect(ports[j],ports[j+1])
                before=len(free(u));rule=u.rewrite(a,b);after=len(free(u));assert after<=before
                counts[rule]+=1;changes[before-after]+=1
    return dict(rules=dict(counts),free_port_losses=dict(changes),trials=sum(counts.values()))

def run():return dict(hereditary=hereditary(),dual=dual(),interface=interface_audit())
if __name__=='__main__':
    data=run();open('g180_results.json','w').write(json.dumps(data,separators=(',',':'))+'\n');print(json.dumps({k:v.get('stats',v) for k,v in data.items()},indent=2))
