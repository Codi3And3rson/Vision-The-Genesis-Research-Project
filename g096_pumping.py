"""Positive-growth induced open-subnet embedding certificates.
An unconnected port is an interface wildcard, but cannot gain an internal bond.
A sequence reducing only patch agents is valid in any larger embedding: the
external context is untouched except reattachment of its boundary endpoints.
"""
import itertools,json
from collections import Counter
from genesis_kernel import Universe,ARITY
from g064_recurrence import rooted,canon,native_step,verify_mapping

def induced(u,ids):
    v=Universe(capacity=128,fuel=1000);v.agents={a:u.agents[a] for a in ids};v.next_id=max(ids)+1
    for a,b in u.wires.items():
        if a<b and a[0] in ids and b[0] in ids:v.connect(a,b)
    v.validate();return v

def embedding(a,b):
    root=min(a.agents)
    for r in b.agents:
        if a.agents[root]!=b.agents[r]:continue
        m={root:r};rev={r:root};todo=[root];ok=True
        for x in todo:
            for p in range(ARITY[a.agents[x]]+1):
                y=a.wires.get((x,p))
                if not y:continue
                z=b.wires.get((m[x],p))
                if not z or z[1]!=y[1] or b.agents[z[0]]!=a.agents[y[0]]:ok=False;break
                if y[0] in m:
                    if m[y[0]]!=z[0]:ok=False;break
                elif z[0] in rev:ok=False;break
                else:m[y[0]]=z[0];rev[z[0]]=y[0];todo.append(y[0])
            if not ok:break
        if not ok or len(m)!=len(a.agents):continue
        if any(b.wires.get((m[x],p),(None,None))[0] in rev for x in m for p in range(ARITY[a.agents[x]]+1) if (x,p) not in a.wires):continue
        return m
    return None

def patch_search(u,maxsize=6,steps=16):
    seen=set();counts=Counter()
    for size in range(2,min(maxsize,len(u.agents))+1):
        for ids in itertools.combinations(u.agents,size):
            a=induced(u,set(ids))
            if not a.active_pairs() or len(rooted(a,min(ids))[1])!=size:continue
            if all({a.agents[x] for x in p}!={'gamma','delta'} for p in a.active_pairs()):continue
            k=canon(a)
            if k in seen:continue
            seen.add(k);counts['patches']+=1
            for mode in ('mixed','cleanup'):
                v=Universe.from_state(a.state());ps=[];counts['walks']+=1
                for _ in range(steps):
                    pairs=v.active_pairs()
                    if not pairs:break
                    p=min(pairs,key=lambda p:(({v.agents[x] for x in p}=={'gamma','delta'})==(mode=='cleanup'),p))
                    v.rewrite(*p);ps.append(p);counts['rewrites']+=1
                    if len(v.agents)>size:
                        m=embedding(a,v)
                        if m:
                            return dict(status='pump',counts=dict(counts),patch=a.state(),patch_ids=ids,pairs=ps,terminal=v.state(),mapping=m,increment=len(v.agents)-size)
    return dict(status='unresolved',counts=dict(counts))

def replay(u,patch,pairs,rounds,initial_mapping=None):
    """Run same native patch sequence in actual larger context each round."""
    a=Universe.from_state(patch);m=dict(initial_mapping or {x:x for x in a.agents});base=len(u.agents);trace=[];inc=None
    for _ in range(rounds):
        old=Universe.from_state(patch);ids=dict(m);start=len(u.agents);outside=set(u.agents)-set(m.values())
        assert verify_mapping(a,induced(u,set(m.values())),m)
        for p in pairs:
            q=tuple(sorted(ids[x] for x in p));b0=old.next_id;v0=u.next_id
            old.rewrite(*p);trace.append(native_step(u,q));ids.update({x:v0+x-b0 for x in range(b0,old.next_id)})
        em=embedding(a,old);assert em
        m={x:ids[y] for x,y in em.items()};assert outside<=set(u.agents)
        assert verify_mapping(a,induced(u,set(m.values())),m)
        if inc is None:inc=len(u.agents)-start;assert inc>0
        assert len(u.agents)-start==inc
    assert len(u.agents)==base+inc*rounds
    return dict(rounds=rounds,increment=inc,trace=trace,terminal=u.state())

def experiment():
    rows=[]
    for r in json.load(open('g095_cycle_growth.json')):
        if r['status']!='not_found':continue
        u=Universe.from_state(r['initial']);start=u.state();prefix=[];w=patch_search(u)
        if w['status']!='pump':
            # One native mixed rewrite exposes the final inherited witness.
            p=min(u.active_pairs(),key=lambda p:({u.agents[x] for x in p}!={'gamma','delta'},p))
            prefix.append(native_step(u,p));w=patch_search(u,maxsize=7,steps=24)
        row=dict(group=r['group'],index=r['index'],initial=start,prefix=prefix,**w)
        if w['status']=='pump':row['replay']=replay(u,w['patch'],w['pairs'],16)
        rows.append(row)
    return dict(counts=dict(Counter(x['status'] for x in rows)),rows=rows)
if __name__=='__main__':
    d=experiment();print(d['counts'],sum(x['counts']['patches'] for x in d['rows']),flush=True);json.dump(d,open('g096_pumping.json','w'),separators=(',',':'))
