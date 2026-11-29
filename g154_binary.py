"""Binary-only mirrored companion retirement and matched transducer.
No edits after root initialization. Exact native normal forms certify each admitted root.
"""
import json,random,collections,itertools
from pathlib import Path
from genesis_kernel import Universe
from g143_guard import clone,wires,cut,components,same
from g151_turnover import sub
from g144_conditional import MATCHES,matching,present,contract
from g145_rendezvous import certificate,native
from g152_cascade import with_matching

def mirror(u,edge,flip=True):
    v=clone(u);m={a:v.new_agent(s) for a,s in sorted(u.agents.items())}
    def p(z):
        a,i=z;return m[a],3-i if i and flip and u.agents[a]=='gamma' else i
    for x,y in wires(u):
        if (x,y)!=edge:v.connect(p(x),p(y))
    cut(v,*edge)
    for x in edge:v.connect(x,p(x))
    v.validate();return v

def normalize(u,seed,limit=512,cap=256):
    v=clone(u);rng=random.Random(seed);trace=[];peak=len(v.agents);hist=collections.Counter()
    while v.active_pairs() and len(trace)<limit and len(v.agents)<=cap:
        q=rng.choice(v.active_pairs());hist[v.rewrite(*q)]+=1;trace.append(q);peak=max(peak,len(v.agents))
    status='empty' if not v.agents else 'terminal' if not v.active_pairs() else 'budget'
    return dict(status=status,trace=trace,peak=peak,hist=dict(hist),final=v.state())

def install_raw(p,order,data):
    """Three relay lanes for one tap pair: original restoration, mirrored
    restoration, resource. A second two-lane relay closes the second mirrored boundary.
    Only the source principal matching varies in matched-input controls.
    """
    u=clone(data['resource']);rid=set(u.agents);mp={a:u.new_agent(s) for a,s in sorted(p.agents.items())};cm={a:u.new_agent(s) for a,s in sorted(p.agents.items()) if a not in order}
    # A,B are first-level relays, C is the third lane expander.
    rr=[[u.new_agent('delta') for _ in range(3)] for a in order]
    def endpoint(z,mirror=False):
        a,i=z
        if a not in order:
            return (cm[a],3-i if mirror and i and p.agents[a]=='gamma' else i) if mirror else (mp[a],i)
        j=order.index(a);A,B,C=rr[j];assert i in (1,2)
        if i==1:return (C,1) if mirror else (A,1)
        # The first tap uses a loop and a preconnected reflected endpoint.
        return (B,2 if mirror else 1)
    for a,b in wires(p):
        if a[0] in order and b[0] in order and a[1]==b[1]==0:
            u.connect((mp[a[0]],0),(mp[b[0]],0));continue
        if (order[0],2) in (a,b):
            x=b if a==(order[0],2) else a;assert x[0] not in order
            u.connect(endpoint(x),endpoint(x,True));B=rr[0][1];u.connect((B,1),(B,2));continue
        u.connect(endpoint(a),endpoint(b));u.connect(endpoint(a,True),endpoint(b,True))
    for j,(a,(A,B,C)) in enumerate(zip(order,rr)):
        u.connect((mp[a],1),(A,0));u.connect((mp[a],2),(B,0));u.connect((A,2),(C,0));u.connect((C,2),tuple(data['ends'][j]))
    m=matching(p,order);idx=MATCHES.index(m);pending=[]
    for i,j in m:
        pending.append(tuple(sorted((mp[order[i]],mp[order[j]]))))
        pending.extend(tuple(sorted((rr[i][k],rr[j][k]))) for k in range(3))
    u.validate();return u,pending,set(mp.values())-set(mp[a] for a in order)|set(cm.values()),[mp[a] for a in order],rr,idx

def install(p,order,data):
    u,pending,pid,tapids,rr,idx=install_raw(p,order,data);rid={a for a,s in data['resource']['agents']}
    ref,deps,_=certificate(u,pending);assert same(ref,native(u,pending)[0]);assert same(sub(ref,rid),clone(data['branches'][idx]['initial']));assert set(ref.agents)==pid|rid
    assert all((a[0] in rid)==(b[0] in rid) for a,b in wires(ref))
    v=clone(p);m=matching(p,order)
    for i,j in m:v.rewrite(*sorted((order[i],order[j])))
    a,b=next((order[i],order[j]) for i,j in m if i==0 or j==0)
    x,y=p.wires[a,2],p.wires[b,2];assert x[0] not in order and y[0] not in order
    edge=tuple(sorted((x,y)));assert v.wires[x]==y
    w=mirror(v,edge,True);from g064_recurrence import canon
    assert canon(w)==canon(sub(ref,pid))
    return u,ref,pending,rid,pid,idx,deps

def trial(root,ref,pending,rid,pid,bound,seed):
    u=clone(root);v=clone(ref);r=set(rid);p=set(pid);pending=set(pending);rng=random.Random(seed);trace=[];peak=len(u.agents);complete=extinct=None;checks=0;hist=collections.Counter();after=0
    for j in range(4096):
        q=rng.choice(u.active_pairs());n=u.next_id;rule=u.rewrite(*q);trace.append(q)
        if q in pending:
            assert rule=='delta-delta';pending.remove(q)
            if not pending:complete=j+1
        else:
            assert q in v.active_pairs();g=p if set(q)<=p else r;assert set(q)<=g
            if g is p:hist[rule]+=1
            v.next_id=n;assert v.rewrite(*q)==rule;g.difference_update(q);g.update(range(n,u.next_id))
            if not p and extinct is None:extinct=j+1
        assert same(contract(u,pending),v);checks+=1;assert len(u.agents)==len(v.agents)+2*len(pending);assert len(u.agents)<=bound;peak=max(peak,len(u.agents))
        if not pending and not p:
            after+=1
            if after>=64:break
    else:raise AssertionError('budget')
    return dict(seed=seed,trace=trace,final=u.state(),peak=peak,complete=complete,extinct=extinct,checks=checks,parent_hist=dict(hist))

def survey():
    cores=json.loads(Path('g136_cores.json').read_text())['rows'];rows=[]
    for c in cores:
        u=clone(c['min_state']);rng=random.Random(154001);states=[(0,u.state(),wires(u))]
        for j in range(1,65):
            u.rewrite(*rng.choice(u.active_pairs()))
            if j%16==0:states.append((j,u.state(),rng.sample(wires(u),3)))
        for j,st,es in states:
            u=clone(st)
            for edge in es:
                for flip in (False,True):
                    root=mirror(u,edge,flip);a=normalize(root,154002);b=None
                    if a['status']=='empty':
                        b=normalize(root,154003);assert b['status']=='empty' and a['hist']==b['hist']
                    if flip:assert a['status']=='empty'
                    rows.append(dict(parent=c['id'],frontier=j,edge=edge,flip=flip,root=root.state(),reference=a,alternate=b))
        print('survey',c['id'],len(rows),flush=True)
    return rows

if __name__=='__main__':
    s=survey();Path('g154_mirror.json').write_text(json.dumps(dict(rows=s),indent=2)+'\n');print(collections.Counter((r['flip'],r['reference']['status']) for r in s),flush=True)
