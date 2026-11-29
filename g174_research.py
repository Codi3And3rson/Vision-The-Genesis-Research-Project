"""Minimal causal deficits and core-guided native parent selection. No kernel edits."""
from g173_compat import *
import random

def demands(z):return {freeze(k):v for k,v in z['demands']}
def minimal(A,d,cap=5000):
    d=dict(d);history=[];z=A.check(d,cap);assert z['status']=='excluded'
    while True:
        changed=False
        for key in sorted(d):
            while d.get(key,0):
                t=dict(d);t[key]-=1
                if not t[key]:del t[key]
                q=A.check(t,cap);history.append(q)
                if q['status']!='excluded':break
                d=t;z=q;changed=True
        if not changed:break
    relax=[]
    for key in sorted(d):
        t=dict(d);t[key]-=1
        if not t[key]:del t[key]
        q=A.check(t,cap);assert q['status']!='excluded';relax.append(q)
    return dict(core=z,relax=relax,history=history,minimal=all(x['status']=='reachable' for x in relax))

def prior():
    z=load('g173_results.json');roots={r['label']:r for r in load('g168_repair.json')['rows']};states,_=phase_states()
    for cat,rs in [('redesign',z['redesign']),('higher',z['higher']),('alternate',load('g173_alternate.json')['rows'])]:
        for x in rs:
            r=roots[x['label']];P=clone(r['root']);trace=x['trace'] if cat=='alternate' else r['split_trace'][:x['prefix']]
            for p in trace:P.rewrite(*p)
            D=clone(states[x.get('phase',31)]);yield cat,x,P,D

def extract():
    rows=[]
    for cat,x,P,D in prior():
        bad=[z for z in [s['full'] for s in x['single']]+x['pairs']+x['joint'] if z['status']=='excluded']
        if not bad:continue
        b=max(bad,key=lambda z:(len(z['demands']),sum(v for _,v in z['demands'])))
        T,_=product(P,D);C=Constraints(P,T,x['K']);A=Compatibility(C);z=minimal(A,demands(b))
        for q in z['relax']:
            if q['status']=='reachable':replay(C,P,q)
        rows.append(dict(category=cat,label=x['label'],prefix=x.get('prefix'),attempt=x.get('attempt'),phase=x.get('phase',31),K=x['K'],root=P.state(),initial=b,**z))
        print('core',len(rows),cat,x['label'],len(b['demands']),len(z['core']['demands']),z['minimal'],flush=True)
    save('g174_cores.json',dict(rows=rows));return rows

def relief(rows):
    states,_=phase_states();out=[]
    for label in sorted({r['label'] for r in rows}):
        pool=[r for r in rows if r['category']=='redesign' and r['label']==label and r['minimal']]
        for r in sorted(pool,key=lambda r:(-len(r['core']['demands']),-sum(v for _,v in r['core']['demands']),r['prefix']))[:2]:
            P=clone(r['root']);D=clone(states[r['phase']]);T,_=product(P,D);d=demands(r['core']);tests=[]
            for k in range(r['K']+1,r['K']+4):
                C=Constraints(P,T,k);A=Compatibility(C);z=A.check(d,5000);w=replay(C,P,z) if z['status']=='reachable' else None
                tests.append(dict(K=k,q=C.q,result=z,witness=w))
                if w:break
            out.append(dict(label=label,prefix=r['prefix'],initial_K=r['K'],core=r['core']['demands'],tests=tests));print('relief',label,r['prefix'],[(t['K'],t['result']['status']) for t in tests],flush=True)
    save('g174_relief.json',dict(rows=out));return out

def redesign(rows):
    states,_=phase_states();D=clone(states[31]);rng=random.Random(174);out=[];seen={canon(P) for _,_,P,_ in prior()};roots=load('g168_repair.json')['rows']
    for r in roots:
        label=r['label'];pool=[x for x in rows if x['label']==label and x['category']=='redesign' and x['minimal']];b=max(pool,key=lambda x:(len(x['core']['demands']),sum(v for _,v in x['core']['demands'])))
        d=demands(b['core']);P=clone(b['root']);candidates=[];attempts=0
        for a in range(60):
            u=clone(P);tr=[];n=rng.choice((1,2,3,4,5,6,8,10));attempts+=1
            for i in range(n):
                ps=sorted(u.active_pairs())
                if not ps:break
                p=rng.choice(ps);u.rewrite(*p);tr.append(p)
                if len(components(u))!=1:break
            if len(tr)!=n or len(components(u))!=1:continue
            c=canon(u)
            if c in seen:continue
            seen.add(c);T,_=product(u,D);C=Constraints(u,T,4);A=Compatibility(C)
            nd={k:C.target[k] for k in d if C.target[k]};z=A.check(nd,1500)
            if z['status']=='reachable':replay(C,u,z)
            missing=sum(max(0,v-len(C.groups[k])) for k,v in C.target.items())
            rank=(z['status']!='reachable',missing,sum(nd.values()),n,a)
            candidates.append(dict(attempt=a,trace=tr,root=u.state(),rank=rank,core=z,missing=missing))
            if len(candidates)==8:break
        selected=sorted(range(len(candidates)),key=lambda i:candidates[i]['rank'])[:2]
        if candidates and 0 not in selected:selected.append(0)
        for i in selected:
            u=clone(candidates[i]['root']);T,_=product(u,D);candidates[i]['endpoint']=solve(u,T,4,10000)
        out.append(dict(label=label,base_prefix=b['prefix'],base=P.state(),base_core=b['core']['demands'],attempts=attempts,candidates=candidates,selected=selected))
        print('design',label,len(candidates),sum(x['core']['status']=='reachable' for x in candidates),[(i,candidates[i]['endpoint']['complete'],bool(candidates[i]['endpoint']['witness'])) for i in selected],flush=True)
    save('g174_design.json',dict(rows=out));return out

def daughters(rows):
    states,_=phase_states();ds=[(f'264-phase-{i}',clone(states[i]),12,52) for i in (25,29)]
    for r in load('g136_cores.json')['rows']:
        if r['id']!='264':ds.append((r['id'],clone(r['min_state']),r['minimum'],r['maximum']))
    rng=random.Random(17402);out=[]
    for label,D,lo,hi in ds:
        u=clone(D);tr=[];mn=mx=len(u.agents)
        for _ in range(128):
            p=rng.choice(sorted(u.active_pairs()));u.rewrite(*p);tr.append(p);mn=min(mn,len(u.agents));mx=max(mx,len(u.agents));assert lo<=mn<=mx<=hi and len(components(u))==1
        assert not set(D.agents)&set(u.agents)
        tests=[]
        for family in sorted({r['label'] for r in rows}):
            pool=[r for r in rows if r['label']==family and r['category']=='redesign' and r['minimal']]
            b=min(pool,key=lambda r:(len(r['core']['demands']),sum(v for _,v in r['core']['demands']),r['prefix']));P=clone(b['root']);T,_=product(P,D);z=solve(P,T,4,10000);tests.append(dict(label=family,prefix=b['prefix'],root=P.state(),result=z))
        out.append(dict(label=label,root=D.state(),inherited_bounds=[lo,hi],trace=tr,final=u.state(),observed_range=[mn,mx],tests=tests));print('daughter',label,len(D.agents),mn,mx,[(z['result']['complete'],bool(z['result']['witness'])) for z in tests],flush=True)
    save('g174_daughters.json',dict(rows=out));return out

if __name__=='__main__':
    import sys
    for task in sys.argv[1:] or ['extract','relief','redesign','daughters']:
        if task=='extract':extract()
        else:globals()[task](load('g174_cores.json')['rows'])
