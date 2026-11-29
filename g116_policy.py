"""Port-local policy synthesis and scheduling perturbations."""
from g115_period import *
from collections import defaultdict

def view(u,p,r):
    def oriented(a,b):
        order=[a,b];idx={a:0,b:1};d={a:0,b:0}
        for x in order:
            for i in range(3):
                q=u.wires.get((x,i))
                if q is None:continue
                y,j=q
                if y not in idx and d[x]<r:idx[y]=len(order);order.append(y);d[y]=d[x]+1
        return tuple((u.agents[x],)+tuple(('free',) if (x,i) not in u.wires else ('in',idx[u.wires[x,i][0]],u.wires[x,i][1]) if u.wires[x,i][0] in idx else ('out',u.agents[u.wires[x,i][0]],u.wires[x,i][1]) for i in range(3)) for x in order)
    return min(oriented(*p),oriented(*p[::-1]))

def dataset():
    out=[]
    for i,r in enumerate(read('g115_certificates.json')['rows']):
        targets={canon(clone(e['initial'])) for e in r['period']}
        for j,e in enumerate(r['period']):
            u=clone(e['initial']);desired=canon(clone(e['terminal']));assert mixed_cycle(u)
            for p in u.active_pairs():
                v=clone(u);v.rewrite(*p);good=canon(v)==desired;inside=canon(v) in targets
                out.append(dict(family=i,phase=j,initial=u.state(),pair=list(p),target=v.state(),good=good,inside=inside,passive=len(passive(v)[0]),growth=bool(mixed_cycle(v))))
    return out

def fit(rows,r):
    groups=defaultdict(set)
    for x in rows:groups[view(clone(x['initial']),tuple(x['pair']),r)].add(x['good'])
    return groups

def recover(initial,targets,depth=8,bound=22,limit=500):
    u=clone(initial);nodes=[u];parents=[None];ds=[0];keys={canon(u):0};c=Counter();cut=False
    for i,v in enumerate(nodes):
        k=canon(v)
        if k in targets:
            seq=[];j=i
            while parents[j] is not None:
                a,p=parents[j];seq.append(p);j=a
            seq.reverse();w=clone(u)
            for p in seq:w.rewrite(*p);assert not passive(w)[0]
            assert canon(w) in targets
            return dict(status='returned',steps=len(seq),trace=seq,terminal=w.state(),nodes=len(nodes),stats=dict(c))
        if i>=limit:return dict(status='node_budget',nodes=len(nodes),stats=dict(c))
        if ds[i]>=depth:cut=True;continue
        c['expanded']+=1
        for p in v.active_pairs():
            w=clone(v);w.rewrite(*p);c['native_options']+=1
            if passive(w)[0]:c['shed']+=1;continue
            if len(w.agents)>bound:cut=True;c['population_cut']+=1;continue
            if free(w)!=free(u):c['free_loss']+=1;continue
            k=canon(w)
            if k not in keys:keys[k]=len(nodes);nodes.append(w);parents.append((i,list(p)));ds.append(ds[i]+1)
    return dict(status='window_exhausted' if cut else 'complete_no_return',nodes=len(nodes),stats=dict(c))

def experiment():
    rows=dataset();hist=[]
    for r in range(8):
        g=fit(rows,r);conflict={k for k,v in g.items() if len(v)>1}
        hist.append(dict(radius=r,classes=len(g),conflicting_classes=len(conflict),ambiguous_options=sum(view(clone(x['initial']),tuple(x['pair']),r) in conflict for x in rows)))
    radius=next(x['radius'] for x in hist if not x['conflicting_classes']);g=fit(rows,radius);allow={k for k,v in g.items() if v=={True}};c=Counter();rr=read('g115_certificates.json')['rows'];runs=[]
    for i,row in enumerate(rr):
        u=clone(row['initial']);v=clone(u);rng=random.Random(116000+i);peak=len(v.agents);period=[clone(e['initial']) for e in row['period']]
        for step in range(1024):
            choices=[p for p in v.active_pairs() if view(v,p,radius) in allow];assert choices
            for p in choices:
                w=clone(v);w.rewrite(*p);assert correspondence(w,period[(step+1)%4]) is not None;c['enabled_checks']+=1
            p=rng.choice(choices);v.rewrite(*p);assert not passive(v)[0] and free(v)==free(u);peak=max(peak,len(v.agents));c['native_steps']+=1
            if step%4==3:assert correspondence(u,v) is not None;c['periods']+=1
        runs.append(dict(family=i,peak=peak,terminal=v.state()))
    loo=[]
    for i in range(3):
        train=[x for x in rows if x['family']!=i];test=[x for x in rows if x['family']==i];g=fit(train,radius);cc=Counter()
        for x in test:
            s=view(clone(x['initial']),tuple(x['pair']),radius);v=g.get(s,set());cc['unknown']+=not v;cc['correct']+=v=={x['good']};cc['wrong']+=v=={not x['good']}
        loo.append(dict(family=i,**cc))
    perturb=[]
    for x in rows:
        if x['good']:continue
        v=clone(x['target']);targets={canon(clone(e['initial'])) for e in rr[x['family']]['period']};a=recover(v,targets);perturb.append(dict(family=x['family'],phase=x['phase'],pair=x['pair'],initial=x['target'],result=a))
    return dict(stats=dict(c),radius=radius,hist=hist,rows=rows,runs=runs,leave_one_out=loo,perturbations=perturb)
if __name__=='__main__':
    a=experiment();write('g116_policy.json',a);print(a['stats'],a['hist'],a['leave_one_out'],Counter(x['result']['status'] for x in a['perturbations']),flush=True)
