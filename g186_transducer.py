"""Payload-bearing returning emitters. All live changes are native rewrites."""
from g186_research import *
from g179_copy import payload,random_payload
from g180_research import copy_net
from g181_research import attach

def fulltree(d):return None if d==0 else (fulltree(d-1),fulltree(d-1))

def prepare(shape,paired,depth):
    G,gr=payload(shape,paired);D,dr=payload(fulltree(depth));D.agents={a:'delta' if s=='gamma' else s for a,s in D.agents.items()};D.validate()
    u=Universe(capacity=10000,fuel=1000000);g=u.new_agent('gamma');d=u.new_agent('delta');u.connect((g,0),(d,0));u.connect((g,1),(d,1))
    gm=attach(u,G);dm=attach(u,D);u.connect((g,2),(gm[gr],0));u.connect((d,2),(dm[dr],0));assert not free(u)
    return u,G,gr,D,dr,gm,dm

def one_cycle(u,parent_ids,G,gr,D,dr,seed,trace,counts):
    # Recover the unique rooted mapping of the prepared transducer.
    ref,_,_,_,_,gm,dm=prepare_from_payloads(G,gr,D,dr)
    m=mapping(ref,component(u,parent_ids));assert m
    old=set(parent_ids);g,d=m[1],m[2];at=u.next_id
    def step(p):
        rule=u.rewrite(*p);trace.append(list(p));counts[rule]+=1;return rule
    assert step((g,d))=='gamma-delta';p,q,r,s=range(at,at+4)
    for i,(T,tr,tm,ctrl,kind) in enumerate(((G,gr,gm,q,'delta'),(D,dr,dm,s,'gamma'))):
        # Independently compute a valid copying schedule on an open reference net.
        w,roots,c=copy_net(T,tr,1,'random',seed+i,kind);assert len(roots)==2 and all(rooted(w,x)[0]==rooted(T,tr)[0] for x in roots)
        v=Universe.from_state(c['initial']);mp={a:m[tm[a]] for a in T.agents};mp[max(v.agents)]=ctrl
        for a,b in c['trace']:
            sa=v.next_id;sb=u.next_id;rule=v.rewrite(a,b);assert step((mp[a],mp[b]))==rule
            mp.update(zip(range(sa,v.next_id),range(sb,u.next_id)))
    parent=set(rooted(u,r)[1]);assert mapping(ref,component(u,parent)) and not old&parent
    jobroot=u.wires[(r,2)][0] # retained G root, only used for a consistency check below
    assert u.agents[jobroot]==G.agents[gr]
    # The only other component formed by this cycle is the copied job.
    new_ids=set(u.agents)-parent
    return parent,new_ids

def prepare_from_payloads(G,gr,D,dr):
    u=Universe(capacity=10000,fuel=1000000);g=u.new_agent('gamma');d=u.new_agent('delta');u.connect((g,0),(d,0));u.connect((g,1),(d,1));gm=attach(u,G);dm=attach(u,D);u.connect((g,2),(gm[gr],0));u.connect((d,2),(dm[dr],0));return u,G,gr,D,dr,gm,dm

def job_reference(G,gr,D,dr):
    u=Universe(capacity=10000,fuel=1000000);gm=attach(u,G);dm=attach(u,D);u.connect((gm[gr],0),(dm[dr],0));return u,gm,dm

def trial(shape,paired,depth,seed,cycles=4):
    G,gr=payload(shape,paired);return trial_payload(G,gr,depth,seed,cycles)

def trial_payload(G,gr,depth,seed,cycles=4):
    D,dr=payload(fulltree(depth));D.agents={a:'delta' if s=='gamma' else s for a,s in D.agents.items()};D.validate()
    u,_,_,_,_,_,_=prepare_from_payloads(G,gr,D,dr);initial=u.state();P=Universe.from_state(initial);parent=set(u.agents);J,gm,dm=job_reference(G,gr,D,dr);trace=[];counts=collections.Counter();rows=[];rng=random.Random(seed)
    for i in range(cycles):
        start=len(trace);old=set(parent);parent,job=one_cycle(u,parent,G,gr,D,dr,seed+2*i,trace,counts);assert mapping(P,component(u,parent));assert len(job)==len(J.agents) and not job&old
        j=component(u,job);jm=mapping(J,j);assert jm and not free(j);emission_end=len(trace)
        leaves={jm[dm[a]] for a in D.agents if D.agents[a]=='epsilon'};assert len(leaves)==2**depth
        live=set(job);peak=len(u.agents)
        while True:
            ps=[p for p in u.active_pairs() if set(p)<=live and not set(p)&leaves]
            if not ps:break
            p=rng.choice(ps);at=u.next_id;counts[u.rewrite(*p)]+=1;trace.append(list(p));live.difference_update(p);live.update(range(at,u.next_id));peak=max(peak,len(u.agents))
        copy_end=len(trace);seen=set();copies=[]
        for e in sorted(leaves):
            assert u.agents[e]=='epsilon';a,p=u.wires[e,0];assert p==0
            ids=set(rooted(u,e)[1]);v=component(u,ids-{e});assert rooted(v,a)[0]==rooted(G,gr)[0] and not seen&ids
            seen|=ids;copies.append(sorted(ids-{e}))
        assert seen==live and len(copies)==2**depth
        # The emitted copies are capped by epsilons: execute their native erasure.
        while live:
            ps=[p for p in u.active_pairs() if set(p)<=live];assert ps
            p=rng.choice(ps);at=u.next_id;counts[u.rewrite(*p)]+=1;trace.append(list(p));live.difference_update(p);live.update(range(at,u.next_id))
        assert set(u.agents)==parent and mapping(P,u)
        rows.append(dict(start=start,emission_end=emission_end,copy_end=copy_end,end=len(trace),parent=sorted(parent),job=sorted(job),copies=copies,leaves=sorted(leaves),peak=peak))
    check_ledger(initial,u.state(),counts)
    return dict(initial=initial,trace=trace,final=u.state(),payload=G.state(),payload_root=gr,job_reference=J.state(),depth=depth,seed=seed,cycles=rows,rules=dict(counts))

def run():
    rows=[];rng=random.Random(186001)
    for n in (1,2,3,6,12):
        for d in (1,2,3):
            sh,ps=random_payload(rng,n);row=trial(sh,ps,d,186100+n*10+d);rows.append(row);print('trial',n,d,len(row['trace']),flush=True)
    return dict(rows=rows)
if __name__=='__main__':
    z=run();open('g186_transducer.json','w').write(json.dumps(z,separators=(',',':'))+'\n')
