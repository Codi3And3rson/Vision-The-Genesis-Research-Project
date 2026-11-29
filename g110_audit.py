"""Exact critical/neutral closure and independent native replay."""
from g110_critical import *
from g108_dynamics import saturate
from g106_flow import normalize,cycle_step
from collections import deque
from pathlib import Path

def rows():
    return [r for p in sorted(Path('.').glob('g110_critical_*.json')) for r in read(p)['rows']]

def principal_free(u):return sum((a,0) not in u.wires for a in u.agents)

def identity(u):
    assert not mixed_pairs(u) and not mixed_cycle(u)
    p=profile(u);st,v,*_=p
    F=sum(defect(v)[1]);D=sum(defect(v)[0]);assert 2*st['paths']==len(v.agents)+2*D+F
    return st['paths']

def rank_certificate(rs):
    keys=sorted({k for r in rs for k in r['changes']});seen={}
    for i,r in enumerate(rs):
        v=tuple(r['changes'].get(k,0) for k in keys);w=tuple(-x for x in v)
        if w in seen:
            j=seen[w];assert any(v);return dict(indices=[j,i],features=keys,changes=[rs[j]['changes'],r['changes']],witnesses=[rs[j],r])
        seen[v]=i
    raise AssertionError('no exact certificate')

def closure(rs,mode='critical',limit=40000):
    ns={};q=[];adj={};c=Counter();hist=Counter();ex={}
    def add(v):
        k=canon(v)
        if k not in ns:ns[k]=v.state();q.append(k)
        return k
    for r in rs:add(clone(r['initial']))
    c['roots']=len(q)
    for k in q:
        if len(q)>limit:return dict(status='budget',stats=dict(c),discovered=len(q),mode=mode)
        u=clone(ns[k]);c['states']+=1;P=len(u.agents)+2*sum(defect(u)[0]);paths=identity(u);ps=u.active_pairs();es=[]
        c['normal_forms']+=not ps
        for p in ps:
            c['candidates']+=1;r=predict(u,p)
            if r['status']=='flow_growth':c['growth_excluded']+=1;continue
            J,C,D,V=(r[x] for x in ('mixed_pairs','cost','delta_defects','delta_potential'));critical=(C==2*J and D==1-2*J)
            if not critical and V==0:c['noncritical_neutral']+=1;ex.setdefault('noncritical_neutral',dict(initial=u.state(),pair=p,prediction=r))
            if (not critical if mode=='critical' else V!=0):c['other_excluded']+=1;continue
            r=verify(u,p);v=clone(r['normal']);assert len(v.agents)+2*sum(defect(v)[0])==P
            fu,fv=sum(defect(u)[1]),sum(defect(v)[1]);assert fv<=fu;assert principal_free(v)>=principal_free(u)
            if critical:assert fv==fu
            if fv<fu:c['free_loss']+=1;ex.setdefault('neutral_free_loss',dict(initial=u.state(),pair=p,prediction=r))
            if not frozen(u)[0] and not frozen(v)[0]:
                assert identity(v)==paths+(fv-fu)//2;c['path_conserved']+=fv==fu
            c['new_frozen']+=len(frozen(v)[0])-len(frozen(u)[0]);c['free_principal_increase']+=principal_free(v)>principal_free(u)
            t=add(v);es.append(t);c['retained']+=1;hist[J,C,D]+=1
        adj[k]=es;c['blocked_active']+=bool(ps) and not es
    indeg=Counter({k:0 for k in adj})
    for es in adj.values():indeg.update(es)
    todo=deque(k for k in adj if not indeg[k]);depth={k:0 for k in adj};removed=0
    while todo:
        k=todo.popleft();removed+=1
        for t in adj[k]:
            depth[t]=max(depth[t],depth[k]+1);indeg[t]-=1
            if not indeg[t]:todo.append(t)
    c['removed']=removed;c['longest']=max(depth.values(),default=0)
    return dict(status='acyclic' if removed==len(adj) else 'cycle',mode=mode,stats=dict(c),hist=[list(k)+[v] for k,v in sorted(hist.items())],examples=ex)

def classify(rs):
    seen=set();out=[];c=Counter()
    for r in rs:
        u=clone(r['initial']);k=canon(u)
        if k in seen:continue
        seen.add(k);z=saturate(u,phases=256,pop=2048)
        c[z['status']]+=1;c['rewrites']+=len(z['pairs']);out.append(z)
    return dict(stats=dict(c),rows=out)

def replay(rs):
    c=Counter()
    for r in rs:
        u=clone(r['initial']);p=r['pairs'][0];v=clone(u);before=identity(v);f=principal_free(v);v.rewrite(*p)
        for p in r['pairs'][1:]:v.rewrite(*p)
        assert canon(v)==canon(clone(r['terminal']));assert delta(u,v)==r['changes'];assert identity(v)==before;assert principal_free(v)>=f
        # Independent reverse mixed order.
        w=clone(u);w.rewrite(*r['pairs'][0]);steps=0
        while mixed_pairs(w):w.rewrite(*mixed_pairs(w)[-1]);steps+=1
        assert steps==2*r['j'] and canon(w)==canon(v)
        c['records']+=1;c['rewrites']+=len(r['pairs']);c['alternative_rewrites']+=steps+1;c['path_conservation']+=1;c['free_principal_increase']+=principal_free(v)>f
    return dict(stats=dict(c),rank_certificate=rank_certificate(rs))

if __name__=='__main__':
    import sys
    rs=rows();mode=sys.argv[1];r=closure(rs,mode) if mode in ('critical','neutral') else classify(rs) if mode=='classify' else replay(rs)
    write(f'g110_{mode}.json',r);print(mode,r.get('status'),r['stats'],flush=True)
