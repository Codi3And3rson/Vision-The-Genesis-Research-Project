"""Exact mixed normalization counts and path-based reconstruction for binary nets.
All predictions verified independently with the founding kernel. Observer only.
"""
from g106_flow import directed,mixed_cycle,clone,mixed_pairs,canon,normalize,inversion
from g107_frozen import frozen,project
from g103_polarity import sign
from genesis_kernel import Universe
from collections import deque,Counter


def profile(u):
    if mixed_cycle(u):return None
    f,_=frozen(u);v=project(u,f);out,inc=directed(v)
    deg={a:len(inc[a]) for a in v.agents};q=deque(sorted(a for a in deg if not deg[a]));order=[]
    while q:
        a=q.popleft();order.append(a)
        for _,p in out[a]:
            b=p[0];deg[b]-=1
            if not deg[b]:q.append(b)
    assert len(order)==len(v.agents)
    src={a:[(a,i) for i in range(3) if sign(v.agents[a],i)==-1 and all(p!=(a,i) for _,p in inc[a])] for a in order}
    sink={a:[(a,i) for i in range(3) if sign(v.agents[a],i)==1 and all(p!=(a,i) for p,_ in out[a])] for a in order}
    pre={};post={}
    for a in order:pre[a]=len(src[a])+sum(pre[p[0]] for p,_ in inc[a])
    for a in reversed(order):post[a]=len(sink[a])+sum(post[p[0]] for _,p in out[a])
    d=sum(pre[a]-1 for a in order if v.agents[a]=='delta');g=sum(post[a]-1 for a in order if v.agents[a]=='gamma')
    assert d==g and d>=0
    paths=sum(len(sink[a])*pre[a] for a in order)
    return dict(steps=d,peak=len(u.agents)+2*d,paths=paths,frozen=len(f)),v,f,src,sink,out,pre,post


def direct(u,path_limit=100000,agent_limit=8192):
    r=profile(u)
    if r is None:return None
    stats,v,f,src,sink,out,_,_=r
    if stats['paths']>path_limit or stats['peak']>agent_limit:return dict(stats=stats,status='budget')
    w=Universe(capacity=max(8192,stats['peak']),fuel=1000000,agents={a:u.agents[a] for a in f},next_id=u.next_id)
    ids={};boundary={};paths=0
    def node(key,kind):
        if key not in ids:ids[key]=w.new_agent(kind)
        return ids[key]
    def link(p,q):
        if p in w.wires:assert w.wires[p]==q
        else:w.connect(p,q)
    def mark(p,q):
        if p in boundary:assert boundary[p]==q
        else:boundary[p]=q
    def emit(path):
        nonlocal paths
        paths+=1;s=path[0][0];t=path[-1][1];ds=[];gs=[];prefix=[];suffix=[]
        for p,q in path:
            a=p[0]
            if v.agents[a]=='delta':
                b=node(('d',s,tuple(prefix),a),'delta');ds.append(((b,0),(b,q[1])));prefix.append((a,q[1]))
        for p,q in reversed(path):
            a=p[0]
            if v.agents[a]=='gamma':
                b=node(('g',t,tuple(suffix),a),'gamma');gs.append(((b,p[1]),(b,0)));suffix.append((a,p[1]))
        row=ds+gs[::-1];assert row
        mark(s,row[0][0]);mark(t,row[-1][1])
        for (_,a),(b,_) in zip(row,row[1:]):link(a,b)
    def walk(p,path):
        a=p[0]
        for q in sink[a]:emit(path+[(p,q)])
        for q,b in out[a]:walk(b,path+[(p,q)])
    for a in sorted(src):
        for p in src[a]:walk(p,[])
    assert paths==stats['paths']
    for p,q in u.wires.items():
        if p>=q:continue
        if p[0] in f and q[0] in f:link(p,q)
        elif p in boundary and q in boundary:link(boundary[p],boundary[q])
        elif p[0] in f and q in boundary:link(p,boundary[q])
        elif q[0] in f and p in boundary:link(boundary[p],q)
    w.validate();assert len(w.agents)==stats['peak'] and not mixed_pairs(w)
    return dict(status='mixed_normal',stats=stats,terminal=w.state())


def verify(u,limit=512):
    r=profile(u)
    if r is None:return dict(cycle=1)
    stats,*_=r
    if stats['steps']>limit or stats['peak']>8192 or stats['paths']>100000:return dict(budget=1)
    w=direct(u);z=normalize(u,steps=limit,pop=8192,check=False)
    assert w['status']==z['status']=='mixed_normal'
    assert stats['steps']==len(z['pairs']) and canon(clone(w['terminal']))==canon(clone(z['terminal'])),(u.state(),w,z)
    return dict(verified=1,steps=stats['steps'],paths=stats['paths'],frozen=stats['frozen'],max_steps=stats['steps'],max_paths=stats['paths'],peak=stats['peak'])
