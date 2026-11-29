"""Complete local predecessor families for closed binary topology.
These are host-side candidate synthesis, never native reverse operations.
"""
from g164_research import *

def inverse_ann_small(u,sp,edge=None):
    # For zero or two exterior endpoints enumerate every auxiliary pairing.
    base=clone(u);base.capacity=10000;base.fuel=1000000
    if edge:
        a,b=edge;assert base.wires.pop(a)==b and base.wires.pop(b)==a
    x,y=[base.new_agent(sp) for _ in range(2)];base.connect((x,0),(y,0));aux=[(a,i) for a in (x,y) for i in (1,2)]
    if edge is None:
        for i in range(1,4):
            v=clone(base);r=[p for j,p in enumerate(aux) if j not in (0,i)];v.connect(aux[0],aux[i]);v.connect(*r);yield v,(x,y)
    else:
        for a,b in itertools.permutations(aux,2):
            v=clone(base);v.connect(a,edge[0]);v.connect(b,edge[1]);v.connect(*[p for p in aux if p not in (a,b)]);yield v,(x,y)

def predecessor_family(u):
    """Enumerates a finite superset with duplicates; exact in closed binary graphs."""
    for b in sorted(blocks(u)):yield 'gamma-delta',*inverse_mixed(u,b)
    ws=wires(u)
    for sp in ('gamma','delta'):
        for v,p in inverse_ann_small(u,sp):yield sp+'-'+sp,v,p
        for e in ws:
            for v,p in inverse_ann_small(u,sp,e):yield sp+'-'+sp,v,p
        for e,f in itertools.permutations(ws,2):
            for a,b in itertools.product((False,True),repeat=2):yield sp+'-'+sp,*inverse_ann(u,sp,e[::-1] if a else e,f[::-1] if b else f)

def audit_small():
    rng=random.Random(164777);stats=collections.Counter();cases=[]
    # Independently generate native source graphs, then find their isomorphic inverse predecessor.
    roots=[random_root(rng,n) for n in (2,4,6,8) for _ in range(80)]
    for u in roots:
        for pair in u.active_pairs():
            v=clone(u);sp=[u.agents[a] for a in pair];ext=[u.wires[a,i] for a in pair for i in (1,2) if u.wires[a,i][0] not in pair];v.rewrite(*pair)
            if sp[0]!=sp[1]:
                n=u.next_id;b=next(b for b in blocks(v) if set(b)==set(range(n,v.next_id)));opts=[inverse_mixed(v,b)];kind='mixed'
            elif len(ext)==4:
                a,b=pair;e=(u.wires[a,1],u.wires[b,2 if sp[0]=='gamma' else 1]);f=(u.wires[a,2],u.wires[b,1 if sp[0]=='gamma' else 2]);opts=[inverse_ann(v,sp[0],e,f)];kind='ann_4'
            else:
                edge=tuple(ext) if ext else None;opts=list(inverse_ann_small(v,sp[0],edge));kind='ann_'+str(len(ext))
            target=canon(u);found=False
            for w,p in opts:
                if canon(w)==target:found=True
                z=clone(w);z.rewrite(*p);assert canon(z)==canon(v);stats['inverse_candidates_checked']+=1
            assert found;stats[kind]+=1
    # Independently check full enumeration on three small endpoints, including empty.
    for u in [Universe(capacity=10000,fuel=1000000),random_root(rng,2),random_root(rng,4)]:
        counts=collections.Counter();keys=set()
        for rule,v,pair in predecessor_family(u):
            w=clone(v);assert w.rewrite(*pair)==rule;assert canon(w)==canon(u);counts[rule]+=1;keys.add(canon(v))
        cases.append(dict(endpoint=u.state(),candidates=dict(counts),unique_predecessors=len(keys)))
    return dict(stats=dict(stats),enumeration=cases,seed=164777)

def bridge_audit():
    z=load('g164_controls.json');rows=[];tot=collections.Counter()
    for i in range(0,len(z['rows']),4):
        r=z['rows'][i];P=clone(r['root']);D=sub(clone(r['final']),set(r['daughter_ids']));T,groups=product(P,D);a,b=groups;pw=[e for e in wires(T) if e[0][0] in a];dw=[e for e in wires(T) if e[0][0] in b];hist=collections.Counter();examples={}
        for sp in ('gamma','delta'):
            c=int(sp=='delta')
            for e,f in itertools.product(pw,dw):
                K=sum(not all(cls(T,p)==1-c for p in w) for w in (e,f));key=sp+':'+str(K);hist[key]+=1
                if key not in examples:
                    v,p=inverse_ann(T,sp,e,f);assert len(components(v))==1;assert phi(T)-phi(v)==1-4*K;w=clone(v);w.rewrite(*p);assert w.agents==T.agents and w.wires==T.wires;examples[key]=dict(edges=[e,f],predecessor=v.state(),pair=p)
        rows.append(dict(index=i,counts=dict(hist),examples=examples));tot.update(hist)
    return dict(rows=rows,totals=dict(tot))
if __name__=='__main__':
    z=audit_small();print(z['stats'],[(c['candidates'],c['unique_predecessors']) for c in z['enumeration']],flush=True);b=bridge_audit();print('bridge',b['totals'],flush=True);save('g164_inverse.json',dict(local=z,bridges=b))
