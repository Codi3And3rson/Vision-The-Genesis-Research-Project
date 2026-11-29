"""Exact last-separation inverse audit and bounded lineage-local restoration."""
from g168_research import *

def H(u):return tuple(sum(cls(u,a)==cls(u,b)==i for a,b in wires(u)) for i in (0,1))
def quota(R,P,K):
    a,b=H(R);c,d=H(P);g=d-b+K;dd=c-a+K;m=phi(P)-phi(R)+4*K-g-dd
    return m,g,dd

def repair(R,P,K,cap=360):
    q=quota(R,P,K);target=canon(P);B=len(blocks(P));stats=collections.Counter();memo=set();witness=[];complete=True
    def dfs(u,left,k,tr):
        nonlocal complete
        if witness:return
        if len(blocks(u))+left[0]-2*sum(left)+(k+1)//2>B:
            stats['motif_pruned']+=1;return
        if not sum(left):
            stats['ledger_endpoints']+=1
            if k==0 and canon(u)==target:witness.extend(tr)
            return
        # A disconnected inactive fragment cannot vanish or join the active target.
        cs=components(u);act={a for p in u.active_pairs() for a in p}
        if any(not s&act for s in cs):stats['inactive_pruned']+=1;return
        key=(left,k,canon(u))
        if key in memo:stats['memo_hits']+=1;return
        if stats['expanded']>=cap:complete=False;return
        memo.add(key);stats['expanded']+=1
        opts=[]
        for p in u.active_pairs():
            i=0 if u.agents[p[0]]!=u.agents[p[1]] else 1 if u.agents[p[0]]=='gamma' else 2
            if not left[i]:continue
            v=clone(u);v.rewrite(*p);stats['native_trials']+=1;j=defect(u,v);l=tuple(x-int(h==i) for h,x in enumerate(left))
            if j>k or k-j>2*(l[1]+l[2]):stats['defect_pruned']+=1;continue
            if len(blocks(v))+l[0]-2*sum(l)+(k-j+1)//2>B:stats['motif_pruned']+=1;continue
            opts.append((len(blocks(v)),p,v,l,k-j))
        for _,p,v,l,j in sorted(opts,key=lambda x:(x[0],x[1])):
            dfs(v,l,j,tr+[p])
            if not complete or witness:return
    if min(q)<0:stats['invalid_quota']+=1
    else:dfs(R,q,K,[])
    return dict(K=K,quota=q,length=sum(q),cap=cap,complete=complete,stats=dict(stats),witness=witness)

def bridge_counts(P,D):
    u,(A,B)=product(P,D);a=[w for w in wires(u) if w[0][0] in A];b=[w for w in wires(u) if w[0][0] in B];counts=collections.Counter();examples={}
    for sp in ('gamma','delta'):
        c=int(sp=='delta')
        for e,f in itertools.product(a,b):
            k=sum(not all(cls(u,p)==1-c for p in w) for w in (e,f));key=sp+':'+str(k);counts[key]+=8
            if key not in examples:
                v,p=inverse_ann(u,sp,e,f);assert len(components(v))==1;z=clone(v);assert z.rewrite(*p)==sp+'-'+sp and z.agents==u.agents and z.wires==u.wires and defect(v,z)==k
                examples[key]=dict(predecessor=v.state(),pair=p)
    assert sum(counts.values())==16*len(a)*len(b)
    return dict(counts=dict(counts),examples=examples,target=u.state())

def run():
    rows=[];known=certified()
    for r in selected():
        P=clone(r['root']);u=clone(P);u.capacity=10000;u.fuel=1000000;trace=[]
        for e in r['events']:
            old=clone(u);p=e['pair'];u.rewrite(*p);trace.append(p)
            if len(components(u))==2:break
        D,R=[local(u,s) for s in sorted(components(u),key=len)];assert len(components(old))==1
        # Every split by annihilation has two surviving exterior splices, one per daughter.
        sp=old.agents[p[0]];assert sp==old.agents[p[1]]
        a,b=p;e=(old.wires[a,1],old.wires[b,2 if sp=='gamma' else 1]);f=(old.wires[a,2],old.wires[b,1 if sp=='gamma' else 2]);assert all(u.wires[x]==y for x,y in (e,f));assert (e[0][0] in D.agents)!=(f[0][0] in D.agents)
        v,q=inverse_ann(u,sp,e,f);assert canon(v)==canon(old);v.rewrite(*q);assert v.agents==u.agents and v.wires==u.wires
        # Isolate the daughter at its actual separation, reach inherited certified phase by full local rounds.
        w=clone(D);dt=[];rounds=0
        while canon(w) not in known:
            ps=w.active_pairs();assert ps and rounds<20
            for z in ps:w.rewrite(*z);dt.append(z)
            rounds+=1
        assert len(components(w))==1
        repairs=[repair(R,P,K) for K in (0,1,2)]
        bc=bridge_counts(P,D)
        row=dict(label=r['label'],root=P.state(),split_trace=trace,split_state=u.state(),daughter=D.state(),remainder=R.state(),daughter_trace=dt,daughter_final=w.state(),daughter_rounds=rounds,split_defect=(len(trace)-(phi(u)-phi(P)))//4,initial_motifs=len(blocks(P)),remainder_motifs=len(blocks(R)),repair=repairs,bridge=bc)
        rows.append(row);print(r['label'],len(trace),len(dt),repairs,bc['counts'],flush=True);save('g168_repair.json',dict(rows=rows))
    return rows
if __name__=='__main__':run()
