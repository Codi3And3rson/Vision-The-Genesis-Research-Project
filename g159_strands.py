"""Single donor bypass strand tracking and exact native inverse lift."""
from genesis_kernel import Universe
from g143_guard import clone,wires,cut,product,components
from g064_recurrence import mapping,canon,verify_mapping

def sub(u,ids):
    v=clone(u);v.agents={a:s for a,s in v.agents.items() if a in ids};v.wires={a:b for a,b in v.wires.items() if a[0] in ids and b[0] in ids};v.validate();return v

def bypass(u,O,D):
    """G-158 projection, kept local to avoid unrelated solver dependencies."""
    O=set(O);assert set(D.agents)==O and O<=set(u.agents)
    v=sub(u,set(u.agents)-O);assert len(D.wires)==3*len(O)
    for x,y in wires(D):
        a,b=u.wires[x],u.wires[y]
        if a[0] in O or b[0] in O:assert a==y and b==x
        else:v.connect(a,b)
    v.validate();return v

def edge(a,b):return tuple(sorted((a,b)))

def transport(u,p,w):
    """Return ('live', edge), ('closed', None) or ('invalid', None).
    An inserted immutable donor may only follow auxiliary annihilation paths.
    """
    if w is None:return 'closed',None
    a,b=p;ids=set(p)
    if not any(x[0] in ids for x in w):return 'live',w
    if u.agents[a]!=u.agents[b] or any(x[0] in ids and x[1]==0 for x in w):return 'invalid',None
    # Follow the local splice and wire path with the marked edge removed.
    sp={}
    for i in (1,2):
        x=(a,i);y=(b,3-i if u.agents[a]=='gamma' else i);sp[x]=y;sp[y]=x
    ends=[]
    for start in w:
        cur=start;seen=set()
        while cur[0] in ids:
            assert cur not in seen;seen.add(cur)
            cur=sp[cur]
            if cur in w:
                assert cur!=start
                return 'closed',None
            cur=u.wires[cur]
        ends.append(cur)
    assert ends[0]!=ends[1]
    return 'live',edge(*ends)

def lift(q,d,w,e,flip=False):
    u,(Q,D)=product(q,d)
    qm=dict(zip(sorted(q.agents),sorted(Q)));dm=dict(zip(sorted(d.agents),sorted(D)))
    a,b=[(qm[x],i) for x,i in w];x,y=[(dm[t],i) for t,i in e]
    if flip:x,y=y,x
    cut(u,a,b);cut(u,x,y);u.connect(a,x);u.connect(b,y)
    u.capacity=max(10000,u.capacity);u.fuel=1000000;u.validate()
    target=sub(u,D);target.connect(x,y)
    return u,qm,D,target

def replay(q,d,w,e,trace,flip=False):
    v=clone(q);u,qm,O,target=lift(q,d,w,e,flip);root=u.state();rtrace=[];status='live';close=None
    # Rebase the smaller graph to the lift's initial IDs and future allocation.
    v=bypass(u,O,target);assert verify_mapping(q,v,qm)
    mp=dict(qm);s=clone(q);checks=1
    for j,p in enumerate(trace,1):
        status,w=transport(s,p,w);assert status!='invalid'
        rp=tuple(mp[a] for a in p);rtrace.append(rp);n=s.next_id;m=u.next_id
        rule=s.rewrite(*p);assert v.rewrite(*rp)==u.rewrite(*rp)==rule
        mp.update(zip(range(n,s.next_id),range(m,u.next_id)))
        assert v.state()==bypass(u,O,target).state();assert verify_mapping(s,v,{a:mp[a] for a in s.agents});checks+=1
        if status=='closed' and close is None:close=j;assert not any((x[0] in O)!=(y[0] in O) for x,y in wires(u))
    assert close is not None;assert sub(u,O).wires==target.wires
    return dict(root=root,trace=rtrace,final=u.state(),bypass_final=s.state(),donor_ids=sorted(O),closure_step=close,checks=checks,return_mapping=mapping(clone(root),sub(u,set(u.agents)-O)))
