"""Quota-specific signature reachability and abstract edge closure; native kernel unchanged."""
from g171_symbolic import *
TYPES=tuple((s,p) for s in ('gamma','delta') for p in range(3))
def sig(a,b):return tuple(sorted((a,b)))
def templates():
    def matches(todo,internal=(),external=()):
        if not todo:yield internal,external;return
        a,*rest=todo
        yield from matches(rest,internal,external+(a,))
        for b in rest:yield from matches([x for x in rest if x!=b],internal+((a,b),),external)
    out=set()
    for sp,sq in [('gamma','delta'),('gamma','gamma'),('delta','delta')]:
        pt=[(sp,1),(sp,2),(sq,1),(sq,2)]
        for intr,ext in matches(list(range(4))):
            for types in itertools.product(TYPES,repeat=len(ext)):
                req={sig((sp,0),(sq,0))}|{sig(pt[a],pt[b]) for a,b in intr}|{sig(pt[a],t) for a,t in zip(ext,types)}
                if sp!=sq:
                    born=[('delta',0)]*2+[('gamma',0)]*2
                    new={sig(('delta',a),('gamma',b)) for a,b in itertools.product((1,2),repeat=2)}
                    new|={sig(born[a],born[b]) for a,b in intr}|{sig(born[a],t) for a,t in zip(ext,types)}
                else:
                    adj=collections.defaultdict(list)
                    def link(a,b):adj[a].append(b);adj[b].append(a)
                    for a,b in intr:link(a,b)
                    for a,b in ([(0,3),(1,2)] if sp=='gamma' else [(0,2),(1,3)]):link(a,b)
                    for i,a in enumerate(ext):link(a,4+i)
                    seen=set();new=set()
                    for a in range(4):
                        if a in seen:continue
                        todo=[a];seen.add(a);end=[]
                        while todo:
                            x=todo.pop()
                            if x>=4:end.append(types[x-4])
                            for y in adj[x]:
                                if y not in seen:seen.add(y);todo.append(y)
                        assert len(end) in (0,2)
                        if end:new.add(sig(*end))
                out.add((frozenset(req),frozenset(new)))
    return sorted(out,key=lambda x:(sorted(x[0]),sorted(x[1])))
def abstract_closure(u,ts):
    edge_types={s[1] for s in signatures(u) if s[0]=='edge'};history=[len(edge_types)]
    while True:
        add=set().union(*(b for a,b in ts if a<=edge_types))
        if add<=edge_types:return edge_types,history
        edge_types|=add;history.append(len(edge_types))
def minimum_budget(C,key,base):
    best=None
    for r,f in C.groups.get(key,[]):
        counts=C.h.counts(r);k=max([0]+[(a-b+s-1)//s for a,b,s in zip(counts,base,(2,1,1))])
        candidate=(k,r.bit_count(),r,f)
        if best is None or candidate<best:best=candidate
    return best
def analyze(R,P,maxk,check_keys=(),solve_ks=()):
    C=Constraints(R,P,maxk);base=quota(R,P,0);keys=sorted(k for k,n in C.target.items() if k[0]!='rule' and n)
    rows=[]
    for key in keys:
        b=minimum_budget(C,key,base)
        rows.append(dict(signature=key,target=C.target[key],min_K=None if b is None else b[0],min_events=None if b is None else b[1]))
    witnesses=[]
    for key in check_keys:
        b=minimum_budget(C,key,base)
        if b is None:continue
        k,_,m,f=b;u,tr,_=C.h.replay(R,m);assert signatures(u)[key]>0 and not m&f
        witnesses.append(dict(signature=key,min_K=k,trace=tr,final=u.state()))
    solves=[]
    for k in solve_ks:
        X=C if k==maxk else Constraints(R,P,k);solves.append(X.solve(R,P,k,1000))
    return dict(max_K=maxk,base=base,events=C.n,terms=len(C.terms),rows=rows,witnesses=witnesses,solves=solves)
def freeze(x):return tuple(map(freeze,x)) if isinstance(x,(tuple,list)) else x
def run():
    ts=templates();old=load('g168_repair.json')['rows'];states,tr=phase_states();out=dict(template_count=len(ts),repair=[],integrated=[],redesign=[],phase_indices=[],abstract_audit=[])
    def put():save('g172_results.json',out)
    for r in old:
        R=clone(r['remainder']);P=clone(r['root']);C=Constraints(R,P,4);keys=[k for k,n in C.target.items() if n and not C.groups[k]]
        z=analyze(R,P,12,keys,(5,8,12));A,h=abstract_closure(R,ts);z.update(label=r['label'],old_missing=keys,abstract_history=h,abstract_excluded=[k for k in keys if (k[0]=='edge' and k[1] not in A) or (k[0]=='star' and any(sig((k[1],i),v) not in A for i,v in enumerate(k[2])))]);out['repair'].append(z);put();print('repair',r['label'],len(keys),sum(x['min_K'] is None for x in z['rows']),[s['stats'] for s in z['solves']],flush=True)
    phases=[];seen=set()
    for i in sorted(range(len(states)-1),key=lambda i:(phi(clone(states[i])),len(clone(states[i]).agents),i)):
        D=clone(states[i]);key=canon(D)
        if key in seen:continue
        seen.add(key);phases.append((i,D))
        if len(phases)==3:break
    out['phase_indices']=[i for i,_ in phases]
    for r in old:
        P=clone(r['root'])
        for i,D in phases:
            T,_=product(P,D);z=analyze(P,T,8,(),(5,8));z.update(label=r['label'],phase=i);out['integrated'].append(z);put();print('integrated',r['label'],i,[s['stats'] for s in z['solves']],flush=True)
    D=phases[0][1]
    for r in old:
        P=clone(r['root']);u=clone(P);pool=[];seen=set()
        for j,p in enumerate(r['split_trace'][:-1],1):
            u.rewrite(*p);assert len(components(u))==1
            if j not in (1,3,6,9,12,15):continue
            c=canon(u)
            if c in seen:continue
            seen.add(c);T,_=product(u,D);C=Constraints(u,T,4);missing=sum(n for k,n in C.target.items() if not C.groups[k]);conf=sum(max(0,n-len(C.groups[k])) for k,n in C.target.items());pstat=collections.Counter();prop=C.propagate(0,0,pstat);pool.append((prop is None,missing,conf,j,u.state()))
        ranks=sorted(pool,key=lambda x:x[:4]);rr=[]
        for reject,missing,conf,j,state in ranks[:2]:
            R=clone(state);T,_=product(R,D);z=analyze(R,T,8,(),(4,8));z.update(prefix=j,root=state,rank=[reject,missing,conf]);rr.append(z)
        out['redesign'].append(dict(label=r['label'],phase=phases[0][0],screen=[dict(prefix=j,rank=[reject,missing,conf]) for reject,missing,conf,j,_ in ranks],selected=rr));put();print('redesign',r['label'],[(x['prefix'],[s['stats'] for s in x['solves']]) for x in rr],flush=True)
    for r in load('g169_audit.json')['rows']:
        R=clone(r['root']);A,h=abstract_closure(R,ts);hist,_=quota_wave(R,tuple(r['q']));u=clone(R);n=0
        for e in hist.events:
            u.rewrite(*e['pair']);assert {k[1] for k in signatures(u) if k[0]=='edge'}<=A;n+=1
        out['abstract_audit'].append(dict(label=r['label'],edge_types=len(A),history=h,native_events=n))
    put();return out
if __name__=='__main__':run()
