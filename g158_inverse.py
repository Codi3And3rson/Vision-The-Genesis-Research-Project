"""Bidirectional partial-wire constraints for closed binary event skeletons.
Each inverse annihilation edge is a path through zero, one or two splice
pairs. Disjoint splice masks are necessary across required output wires.
No unknown wire is assumed absent. Native replay is required for a witness.
"""
from g156_skeleton import *

class Conflict(Exception): pass

def put(w,a,b):
    if a==b or w.get(a,b)!=b or w.get(b,a)!=a:raise Conflict('wire')
    if a in w:return False
    w[a]=b;w[b]=a;return True

def merge(w,v):
    n=0
    for a,b in v.items():n+=put(w,a,b)
    return n

def edges(w):return [(a,b) for a,b in w.items() if a<b]

def inverse_mixed(before,after,st,p,ids):
    a,b=p
    if st[a]=='delta':a,b=b,a
    aux={(x,0):y for x,y in zip(ids,((a,1),(a,2),(b,1),(b,2)))}
    fixed={}
    for x,y in born_edges(ids):put(fixed,x,y)
    out={}
    for x,y in edges(after):
        if x in fixed or y in fixed:
            if fixed.get(x)!=y:raise Conflict('inverse_mixed_internal')
        else:put(out,aux.get(x,x),aux.get(y,y))
    return out

def inverse_ann(before,after,st,p):
    a,b=p;splices=[((a,i),(b,3-i if st[a]=='gamma' else i)) for i in (1,2)]
    # All simple paths through the two disjoint internal splice edges.
    forms=[(0,())]
    for n in (1,2):
        for ix in itertools.permutations(range(2),n):
            for flips in itertools.product((0,1),repeat=n):
                forms.append((sum(1<<i for i in ix),tuple(z for i,f in zip(ix,flips) for z in (splices[i][::-1] if f else splices[i]))))
    opts=[]
    for x,y in edges(after):
        row=[]
        for mask,s in forms:
            chain=(x,)+s+(y,);ws=[pair(chain[i],chain[i+1]) for i in range(0,len(chain),2)]
            if all(before.get(c,d)==d and before.get(d,c)==c for c,d in ws):row.append((mask,set(ws)))
        if not row:raise Conflict('inverse_ann_path')
        opts.append(row)
    # Disjoint masks support; only four possible combined masks.
    left=[{0}]
    for row in opts:left.append({a|m for a in left[-1] for m,_ in row if not a&m})
    if not left[-1]:raise Conflict('inverse_ann_capacity')
    right=[set() for _ in range(len(opts)+1)];right[-1]={0}
    for i in range(len(opts)-1,-1,-1):right[i]={a|m for a in right[i+1] for m,_ in opts[i] if not a&m}
    out={}
    for i,row in enumerate(opts):
        good=[w for m,w in row if any(not(a&b or a&m or b&m) for a in left[i] for b in right[i+1])]
        for x,y in set.intersection(*good):put(out,x,y)
    return out

def solve_bi(st,ev,m,dm,d,pin=None,limit=64,seed=None):
    W=[{} for _ in st];stats=collections.Counter();P=set(m.values());D=set(dm.values());assert not P&D
    assert set(st[-1])==P|D
    def check_last():
        if any((a[0] in D)!=(b[0] in D) for a,b in W[-1].items()):raise Conflict('cross')
    try:
        if pin is not None:merge(W[0],pin.wires)
        if seed:merge(W[0],seed)
        if d is not None:
            for a,b in wires(d):put(W[-1],(dm[a[0]],a[1]),(dm[b[0]],b[1]))
        for t,(p,ids) in enumerate(ev):put(W[t],(p[0],0),(p[1],0))
        inv={b:a for a,b in m.items()}
        for k in range(limit):
            stats['passes']+=1;changes=0;check_last()
            for a,b in edges(W[0]):changes+=put(W[-1],(m[a[0]],a[1]),(m[b[0]],b[1]))
            for a,b in edges(W[-1]):
                if a[0] in P and b[0] in P:changes+=put(W[0],(inv[a[0]],a[1]),(inv[b[0]],b[1]))
            for t,(p,ids) in enumerate(ev):
                changes+=merge(W[t+1],transfer(W[t],st[t],p,ids));stats['forward_steps']+=1
            check_last()
            for t in range(len(ev)-1,-1,-1):
                p,ids=ev[t];v=inverse_mixed(W[t],W[t+1],st[t],p,ids) if ids else inverse_ann(W[t],W[t+1],st[t],p);changes+=merge(W[t],v);stats['backward_steps']+=1
            if not changes:break
        else:return dict(status='iteration_limit',stats=dict(stats))
        stats['known_root_ports']=len(W[0]);stats['root_ports']=3*len(st[0]);stats['known_all_ports']=sum(map(len,W))
        if pin is not None and W[0]!=pin.wires:raise Conflict('pinned_free_port')
        if pin is None and len(W[0])!=3*len(st[0]):return dict(status='partial',stats=dict(stats),known=edges(W[0]))
        u=Universe(capacity=8192,fuel=1000000,agents=st[0].copy(),next_id=max(st[0],default=0)+1,wires=W[0].copy());u.validate();v=clone(u);trace=[]
        for t,(p,ids) in enumerate(ev):
            if tuple(sorted(p)) not in v.active_pairs():raise Conflict('native_principal')
            n=v.next_id;v.rewrite(*p);assert list(range(n,v.next_id))==ids;trace.append(p)
            if any(v.wires.get(x)!=y for x,y in W[t+1].items()):raise Conflict('native_wire')
        assert verify_mapping(u,sub(v,P),m)
        if d is not None:assert verify_mapping(d,sub(v,D),dm)
        return dict(status='native_connected' if len(components(u))==1 else 'native_disconnected',stats=dict(stats),root=u.state(),trace=trace,final=v.state(),mapping=m,donors=dm)
    except Conflict as e:return dict(status='reject_'+str(e),stats=dict(stats))

def donor_build(order,assign,donor_slots,delays=None):
    st,ev,m,o=build(order,assign,delays);n=max(st[0],default=0)+1;k=len(donor_slots)
    f=lambda a:a if a<n else a+k
    st=[{f(a):sp for a,sp in s.items()} for s in st];ev=[(tuple(f(a) for a in p),[f(a) for a in ids]) for p,ids in ev];m={f(a):f(b) for a,b in m.items()};out={s:f(a) for s,a in o.items()};old={}
    for j,slot in enumerate(donor_slots):
        a=n+j;sp=typ(slot)
        for s in st:s[a]=sp
        m[a]=out[slot];out[slot]=a;old[slot]=a
    assert not set(old.values())&{a for p,ids in ev for a in p+tuple(ids)}
    return st,ev,m,out,old
