"""Complete native rounds and finite-horizon exclusion (closed binary nets)."""
from g165_causal import *

def wave_run(root, rounds=50, pop_cap=640, event_cap=2500):
    u=clone(root);u.capacity=max(10000,pop_cap+2);u.fuel=1000000
    hist=[];trace=[];ends=[];seen={};cycle=None;normal=False;stop='round_limit'
    for j in range(rounds+1):
        sizes=sorted(map(len,components(u)));ps=u.active_pairs()
        hist.append([len(u.agents),len(ps),sizes,len(trace)])
        if not ps:normal=True;stop='normal';break
        if len(u.agents)<=128:
            c=canon(u)
            if c in seen:cycle=[seen[c],j];stop='cycle';break
            seen[c]=j
        if j==rounds:break
        if len(u.agents)+2*sum(u.agents[a]!=u.agents[b] for a,b in ps)>pop_cap:stop='population_cap';break
        if len(trace)+len(ps)>event_cap:stop='event_cap';break
        for p in ps:u.rewrite(*p);trace.append(p)
        ends.append(len(trace))
    exclusions=[]
    for j,(pop,active,sizes,events) in enumerate(hist):
        # n repeated emissions require >= n+1 nonempty components and
        # >= n*12+2 agents for the specified certified daughter family.
        n=max(1,min(len(sizes),max(1,(pop-2)//12+1)))
        if j>=n:exclusions.append((j//n,j,n,len(sizes),pop))
    return dict(root=root.state(),hist=hist,trace=trace,ends=ends,final=u.state(),cycle=cycle,normal=normal,stop=stop,finite_bound=max(exclusions,default=(0,0,0,0,0)),pop_cap=pop_cap,event_cap=event_cap,round_limit=rounds)

def embed_audit(root, trace):
    reg={};r=Tagged(root,reg);s=Tagged(root,reg);t=[]
    for p in trace:t.append(r.step(tuple(p)))
    assert len(set(t))==len(t)
    events=[];ranks={};rounds=0
    while not set(t)<=set(events):
        ps=s.u.active_pairs();assert ps;rounds+=1
        for p in ps:
            e=s.step(p);assert e not in ranks;ranks[e]=rounds;events.append(e)
        assert rounds<=len(t) and len(s.u.agents)<=10000
    assert all(ranks[e]<=i for i,e in enumerate(t,1))
    residual=[e for e in events if e not in set(t)]
    for e in residual:r.step_event(e)
    assert r.tagged_state()==s.tagged_state()
    return dict(length=len(t),rounds=rounds,round_events=len(events),residual=len(residual),ranks=[ranks[e] for e in t],population=len(s.u.agents))

def product_prefix(root,D,K,depth=3,sleep=False,registry=None):
    """Exact causal-labelled endpoints, stricter than unlabelled topology."""
    q=ledger(D,K)[:3];T,_=product(root,D);bp=len(blocks(T));stats=collections.Counter();out=set();reg={} if registry is None else registry
    def dfs(u,tags,dep,c,k,S):
        if dep==depth:
            stats['schedules']+=1
            out.add((c,k,tuple(sorted((tags[a],sp) for a,sp in u.agents.items())),tuple(sorted((tags[a],i,tags[b],j) for (a,i),(b,j) in u.wires.items()))));return
        prior=set(S)
        for p in sorted(u.active_pairs()):
            if sleep and p in prior:stats['sleep_skips']+=1;continue
            a,b=[u.agents[x] for x in p];i=0 if a!=b else 1 if a=='gamma' else 2
            if c[i]>=q[i]:continue
            v=clone(u);assert v.rewrite(*p)==RULES[i];stats['native_trials']+=1
            nk=k+defect(u,v);nc=inc(c,i)
            if nk>K:stats['defect_rejected']+=1;continue
            rem=sum(q)-dep-1
            if K-nk>2*(q[1]+q[2]-nc[1]-nc[2]):stats['defect_infeasible']+=1;continue
            if len(blocks(v))+q[0]-nc[0]-2*rem+(K-nk+1)//2>bp:stats['motif_pruned']+=1;continue
            nt=tags.copy();e=tuple(sorted(nt.pop(a) for a in p))
            for j,a in enumerate(range(u.next_id,v.next_id)):nt[a]=reg.setdefault((e,j),1000000+len(reg))
            dfs(v,nt,dep+1,nc,nk,prior.copy() if sleep else set());prior.add(p)
    dfs(clone(root),{a:i for i,a in enumerate(sorted(root.agents))},0,(0,0,0),0,set());return out,dict(stats)


def run():
    controls=load('g164_controls.json')['rows'];mixed=load('g163_controls.json')['rows'];rows=[]
    for label,rs in [('active',controls),('mixed_age',mixed[::4])]:
        for i,r in enumerate(rs):
            z=wave_run(clone(r['root']));z.update(label=f'{label}_{i}',known_release=len(r['trace']));rows.append(z)
            print(z['label'],z['stop'],len(z['ends']),len(z['trace']),z['finite_bound'],z['hist'][-1],flush=True)
    rng=random.Random(166001)
    for i in range(32):
        P=random_root(rng,(2,4,6,8)[i%4]);z=wave_run(P,rounds=40,pop_cap=256,event_cap=1000);z.update(label=f'small_{i}');rows.append(z)
    states,tr=phase_states()
    for i in (0,9,20,31,42):
        z=wave_run(clone(states[i]),rounds=80,pop_cap=128,event_cap=2500);z.update(label=f'phase_{i}');rows.append(z);print(z['label'],z['stop'],z['cycle'],len(z['ends']),flush=True)
    save('g166_waves.json',dict(rows=rows))
    audits=[]
    for label,rs in [('active',[controls[i] for i in (0,4,8,12,16)]),('mixed_age',mixed[::4])]:
        for i,r in enumerate(rs):
            z=embed_audit(clone(r['root']),r['trace']);z.update(label=f'{label}_{i}',root=r['root'],trace=r['trace']);audits.append(z)
    for i in range(24):
        P=clone(states[i%len(states)]);u=clone(P);tr=[]
        for _ in range(12+12*(i%3)):
            p=rng.choice(u.active_pairs());u.rewrite(*p);tr.append(p)
        z=embed_audit(P,tr);z.update(label=f'phase_random_{i}',root=P.state(),trace=tr);audits.append(z)
    save('g166_embedding.json',dict(rows=audits));print('embedding',len(audits),flush=True)
    results=[]
    for i in (0,4):
        r=controls[i];P=clone(r['root']);D=sub(clone(r['final']),set(r['daughter_ids']))
        for K in (0,1):
            reg={};a,s=product_prefix(P,D,K,3,registry=reg);b,t=product_prefix(P,D,K,3,True,reg);assert a==b
            results.append(dict(index=i,K=K,depth=3,raw=s,reduced=t,endpoints=len(a)));print('prefix',results[-1],flush=True)
    save('g166_prefix.json',dict(rows=results))

if __name__=='__main__':run()
