"""Exact boundary predictions, native replay, and small-cost macro survey."""
from g109_boundary import *
from g106_macro import read,write
from g108_dynamics import dag_generate
from g064_recurrence import matchings
from genesis_kernel import Universe
from itertools import product


def collect(c,h,ex,u,p,r):
    c['checked']+=1;c[r['status']]+=1
    if r['status']=='finite':
        C,J,D,V=(r[k] for k in ('cost','mixed_pairs','delta_defects','delta_potential'))
        h[C,J,D,V]+=1;c['commutations']+=C;c['new_directed_edges']+=len(r['new_edges']);c['two_splices']+=len(r['new_edges'])==2;c['potential_increases']+=V>0;c['neutral']+=V==0;c['max_cost']=max(c['max_cost'],C)
        for name,cond in [('potential_increase',V>0),('equality_productive',V==0 and C>0),('two_splices',len(r['terms'])==2 and r['terms'][1]>0),('large_cost',C>=8)]:
            if cond:ex.setdefault(name,dict(initial=u.state(),pair=p,prediction=r))
    else:ex.setdefault('growth',dict(initial=u.state(),pair=p,prediction=r))


def local(k,n):
    c=Counter();h=Counter();ex={}
    for tail in product(('gamma','delta'),repeat=n):
        base=Universe(capacity=8192,fuel=1000000)
        for t in (k,k)+tail:base.new_agent(t)
        base.connect((1,0),(2,0));ports=[(a,i) for a in base.agents for i in range(3) if (a,i) not in base.wires]
        for es in matchings(ports,True):
            u=clone(base)
            for x,y in es:u.connect(x,y)
            if mixed_pairs(u):continue
            r=verify(u,(1,2));collect(c,h,ex,u,(1,2),r)
    return dict(stats=dict(c),hist=[list(k)+[v] for k,v in sorted(h.items())],examples=ex)


def survey(n,attempts):
    c=Counter();h=Counter();ex={};rows=[];seen=set()
    for u in dag_generate(n,attempts,109000+n):
        d=direct(u);assert d and d['status']=='mixed_normal';v=clone(d['terminal']);c['initial_records']+=1
        first=True;path=[];peak=len(v.agents);status='budget'
        for _ in range(128):
            ps=v.active_pairs()
            if not ps:status='terminal';break
            if first:
                key=canon(v);c['duplicate_boundaries']+=key in seen;seen.add(key)
            options=ps if first else ps[:1];first=False;rr=[]
            for p in options:
                r=verify(v,p);collect(c,h,ex,v,p,r);rr.append((p,r))
            p,r=rr[0];path.append(p)
            if r['status']=='flow_growth':status='flow_growth';v=clone(r['terminal']);break
            path+=r['pairs'];v=clone(r['normal']);peak=max(peak,len(v.agents))
            if peak>512:break
        c['class_'+status]+=1;rows.append(dict(initial=u.state(),normalized=d['terminal'],path=path,status=status,terminal=v.state(),peak=peak))
    return dict(n=n,attempts=attempts,stats=dict(c),hist=[list(k)+[v] for k,v in sorted(h.items())],examples=ex,rows=rows)

if __name__=='__main__':
    import sys
    if sys.argv[1]=='local':
        k=sys.argv[2];n=int(sys.argv[3]);r=local(k,n);write(f'g109_local_{k}_{n}.json',r)
    else:n=int(sys.argv[1]);r=survey(n,int(sys.argv[2]));write(f'g109_survey_{n}.json',r)
    print(r['stats'],flush=True)
