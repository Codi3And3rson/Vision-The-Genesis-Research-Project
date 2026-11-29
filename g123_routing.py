"""Exact symbolic phase provenance and compensation constraints (observer only)."""
from g122_lineage import *
import networkx as nx
from g119_period import Raw
from copy import deepcopy

def bv(n,T):return f'(_ bv{n} {T})'
def label(t,x):return f'l{t}_{x[0]}_{x[1]}'
def bor(*xs):return '(bvor '+' '.join(xs)+')' if len(xs)>1 else xs[0]
def implies(p,q):return f'(=> {p} {q})'
def eq(a,b):return f'(= {a} {b})'
def add_provenance(st,ev,m):
    T=len(ev);lines=[]
    def add(x):lines.append('(assert '+x+')')
    for t,ag in enumerate(st):
        ps=ports(ag)
        for x in ps:
            lines.append(f'(declare-const {label(t,x)} (_ BitVec {T}))')
            add(implies(f'(not {OR([edge(t,x,y) for y in ps if x!=y])})',eq(label(t,x),bv(0,T))))
        for x,y in combinations(ps,2):add(implies(edge(t,x,y),eq(label(t,x),label(t,y))))
    for t,(p,birth) in enumerate(ev):
        a,b=p;ag=st[t];ps=ports(st[t+1]);tag=bv(1<<t,T)
        if birth:
            if ag[a]=='delta':a,b=b,a
            back=dict(zip([(x,0) for x in birth],[(a,1),(a,2),(b,1),(b,2)]));q,r,s,v=birth
            fixed={frozenset(e) for e in [((q,1),(s,1)),((q,2),(v,1)),((r,1),(s,2)),((r,2),(v,2))]}
            for x,y in combinations(ps,2):
                if frozenset((x,y)) in fixed:rhs=tag
                elif (x[0] in birth and x[1]!=0) or (y[0] in birth and y[1]!=0):continue
                else:
                    rhs=label(t,back.get(x,x))
                    if x in back or y in back:rhs=bor(rhs,tag)
                add(implies(edge(t+1,x,y),eq(label(t+1,x),rhs)))
        else:
            z=3 if ag[a]=='gamma' else 0
            f={(a,i):(b,z-i if z else i) for i in (1,2)};f.update({y:x for x,y in list(f.items())})
            for x,y in combinations(ps,2):
                add(implies(edge(t,x,y),eq(label(t+1,x),label(t,x))))
                for u,v in f.items():
                    add(implies(AND(edge(t,x,u),edge(t,v,y)),eq(label(t+1,x),bor(label(t,x),label(t,v),tag))))
                    for k,l in f.items():
                        if k in (u,v):continue
                        add(implies(AND(edge(t,x,u),edge(t,v,k),edge(t,l,y)),eq(label(t+1,x),bor(label(t,x),label(t,v),label(t,l),tag))))
    for a,b in m.items():
        for i in range(3):add(eq(label(0,(a,i)),label(T,(b,i))))
    # phase reachability via Warshall (orientation: predecessor -> consumer).
    for j,(p,_) in enumerate(ev):
        for i in range(T):
            lines.append(f'(define-fun h0_{i}_{j} () Bool (= ((_ extract {i} {i}) {label(j,(p[0],0))}) #b1))')
    for k in range(T):
        for i in range(T):
            for j in range(T):
                lines.append(f'(declare-const h{k+1}_{i}_{j} Bool)');add(eq(f'h{k+1}_{i}_{j}',f'(or h{k}_{i}_{j} (and h{k}_{i}_{k} h{k}_{k}_{j}))'))
    return '\n'.join(lines)

def compensation(st,ev,m,order,mode='balanced'):
    T=len(ev);neg=[i for i,k in enumerate(order) if k!='M'];pos=[i for i,k in enumerate(order) if k=='M'];lines=[add_provenance(st,ev,m)]
    if mode=='balanced':
        for i in neg:
            for j in pos:
                v=f'match_{i}_{j}';lines.extend([f'(declare-const {v} Bool)',f'(assert (=> {v} h{T}_{i}_{j}))'])
        for a,b in ((neg,pos),(pos,neg)):
            for i in a:
                vs=[f'match_{i}_{j}' if a==neg else f'match_{j}_{i}' for j in b];lines.append('(assert '+OR(vs)+')');lines.append('(assert ((_ at-most 1) '+' '.join(vs)+'))')
    elif mode=='any_return':lines.append('(assert '+OR([f'h{T}_{i}_{j}' for i in neg for j in pos])+')')
    else:raise ValueError(mode)
    return '\n'.join(lines)

def fixed_transducer(u,trace,m):
    c=Raw(u);ws=sorted(c.labels);c.labels={w:frozenset({-i-1}) for i,w in enumerate(ws)};weights=[]
    for p in trace:
        a,b=p;weights.append(2 if c.u.agents[a]!=c.u.agents[b] else -2);c.step(tuple(p))
    assert verify_mapping(u,c.u,m)
    boundary=[sorted(c.labels[tuple(sorted(((m[a],i),(m[b],j))))]) for (a,i),(b,j) in ws]
    return dict(wires=ws,parents=[sorted(x) for x in c.parents],boundary=boundary,weights=weights,mapping=m)

def query(spec,mode='balanced',pin=None,timeout=2500):
    st,ev,m=build(spec);s,names=encode(st,ev,m,False,pin=pin)
    if mode!='plain':s+='\n'+compensation(st,ev,m,spec['order'],mode)
    status,model=Solver().run(s,names,timeout=timeout);out=dict(status=status,population=[len(a) for a in st])
    if status=='sat':
        u,tr,c=materialize(st,ev,m,model);t=fixed_transducer(u,tr,m);g=phase_graph(t);z=exact(g,t['weights']);c['compensation']=z;c['phase_edges']=[[a,b,d['lag']] for a,b,d in sorted(g.edges(data=True))];out['witness']=c
        if mode=='balanced':assert z['gain']==0
        if mode=='any_return':assert any(nx.has_path(g,i,j) for i,k in enumerate(spec['order']) if k!='M' for j,l in enumerate(spec['order']) if l=='M')
    return out
