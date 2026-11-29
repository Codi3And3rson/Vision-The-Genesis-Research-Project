"""Targeted constant-population macro closure with explicit owner correspondence."""
from g114_cuts import *
from g112_macro import free,kind
from g064_recurrence import verify_mapping

def correspondence(a,b):
    def components(u):
        unseen=set(u.agents);out=[]
        while unseen:
            _,ids=rooted(u,min(unseen));unseen.difference_update(ids)
            code,order=min((rooted(u,i) for i in ids),key=lambda x:x[0]);out.append((code,order))
        return sorted(out,key=lambda x:x[0])
    aa,bb=components(a),components(b)
    if [x[0] for x in aa]!=[x[0] for x in bb]:return None
    m={x:y for (_,xs),(_,ys) in zip(aa,bb) for x,y in zip(xs,ys)}
    assert verify_mapping(a,b,m)
    oa,ob=owners(a),owners(b);assert all(tuple(sorted(m[z] for z in oa[x]))==ob[y] for x,y in m.items())
    return m

def signature(u):
    o=Counter(owners(u).values())
    return tuple(sorted((tuple(sorted(u.agents[a] for a in p)),n) for p,n in o.items()))

def target(n,attempts,seed):
    rng=random.Random(seed);seen=set()
    for i in range(attempts):
        u=Universe(capacity=8192,fuel=1000000);k=rng.choice(('gamma','delta'))
        for t in (k,k,'gamma','delta')+tuple(rng.choice(('gamma','delta')) for _ in range(n-4)):u.new_agent(t)
        u.connect((1,0),(2,0));u.connect((3,0),(4,0))
        if n>=6:
            # One original dependency is guaranteed to transfer to the mixed pair if the annihilator executes.
            p=rng.choice((1,2));q=3-p if k=='gamma' else p
            u.connect((1,p),(5,0));u.connect((2,q),(rng.choice((3,4)),rng.choice((1,2))))
        r=6 if n>=6 else 5
        # Some roots have extra independent pairs to permit larger balanced batches.
        if n>=8 and i%2==0:
            u.connect((r,0),(r+1,0));r+=2
        slots=[(a,p) for a in range(1,n+1) for p in (1,2) if (a,p) not in u.wires and (a<r or (a,0) in u.wires)]
        for a in range(5,n+1):
            if (a,0) in u.wires:continue
            slots=[s for s in slots if s[0]!=a and (s in u.wires)==False]
            # only attach to agents already rooted; append its slots afterwards
            slots=[s for s in slots if (s[0],0) in u.wires]
            s=rng.choice(slots);slots.remove(s);u.connect((a,0),s);slots.extend([(a,1),(a,2)])
        slots=[(a,p) for a in u.agents for p in (1,2) if (a,p) not in u.wires];rng.shuffle(slots)
        while len(slots)>=2:u.connect(slots.pop(),slots.pop())
        assert not passive(u)[0] and free(u)==0
        z=canon(u)
        if z not in seen:seen.add(z);yield u

def options(u,c):
    ps=u.active_pairs();m,_,_=cuts(u)
    # Two native steps may include a newly exposed second interaction.
    for p in ps:
        if any(b<=frozenset([p]) for b in m):c['first_shed']+=1;continue
        v=clone(u);v.rewrite(*p)
        if free(v)!=free(u):c['first_free_loss']+=1;continue
        assert not passive(v)[0]
        for q in v.active_pairs():
            if kind(v,q)==kind(u,p):continue
            c['two_candidates']+=1
            if local_predict(v,q)[0]:c['second_shed']+=1;continue
            w=clone(v);w.rewrite(*q)
            if free(w)!=free(u):c['second_free_loss']+=1;continue
            assert len(w.agents)==len(u.agents) and not passive(w)[0]
            c['two_retained']+=1;c['new_second']+=q not in ps
            yield [p,q],w
    # Larger simultaneously active balanced batches; 2-step disjoint cases already covered.
    for k in range(2,min(3,len(ps)//2)+1):
        mix=[p for p in ps if kind(u,p)];ann=[p for p in ps if not kind(u,p)]
        for a in combinations(mix,k):
            for b in combinations(ann,k):
                batch=tuple(sorted(a+b));c['large_candidates']+=1
                if any(x<=frozenset(batch) for x in m):c['large_shed']+=1;continue
                w,births=predict(u,batch)
                if free(w)!=free(u):c['large_free_loss']+=1;continue
                assert not passive(w)[0] and len(w.agents)==len(u.agents)
                native(u,batch,w,births);c['large_retained']+=1
                yield list(batch),w

def closure(u,limit=32):
    nodes=[u.state()];keys={canon(u):0};g=nx.DiGraph();g.add_node(0);edges={};c=Counter();sig=signature(u)
    i=0
    while i<len(nodes) and i<limit:
        v=clone(nodes[i]);c['expanded']+=1
        for batch,w in options(v,c):
            c['retained']+=1;c['native_steps']+=len(batch);c['owner_signature_match']+=signature(w)==sig
            k=canon(w)
            if k not in keys:keys[k]=len(nodes);nodes.append(w.state())
            j=keys[k];g.add_edge(i,j);edges.setdefault((i,j),batch)
            # Explicit mapping even on merges, not just cycles.
            assert correspondence(w,clone(nodes[j])) is not None;c['mapping_checks']+=1
        i+=1
    if not nx.is_directed_acyclic_graph(g):
        cy=nx.find_cycle(g);witness=[]
        for a,b in cy:
            v=clone(nodes[a]);batch=edges[a,b];w=clone(v)
            for p in batch:w.rewrite(*p)
            m=correspondence(w,clone(nodes[b]));assert m is not None
            witness.append(dict(initial=v.state(),batch=batch,terminal=w.state(),mapping=m))
        # unrestricted closure, ideal resource observer
        q=quotient(clone(nodes[cy[0][0]]),limit=256,bound=64)
        return dict(status='cycle',stats=dict(c),nodes=len(nodes),witness=witness,unrestricted=q)
    return dict(status='complete_acyclic' if i==len(nodes) else 'node_budget',stats=dict(c),nodes=len(nodes),longest=nx.dag_longest_path_length(g))

def experiment():
    c=Counter();rows=[];examples={}
    for n in (4,6,8,10,12,16):
        selected=0
        for u in target(n,120,114000+n):
            c['generated']+=1
            cc=Counter();opts=list(options(u,cc));c['initial_options']+=len(opts)
            if not opts:continue
            c['qualified']+=1
            for b,w in opts:
                if signature(u)==signature(w):c['initial_owner_signature_match']+=1
                if len(b)==2 and b[1] not in u.active_pairs():examples.setdefault('new_second',dict(initial=u.state(),batch=b,terminal=w.state()))
            if selected>=16:continue
            selected+=1;r=closure(u);c['closures']+=1;c[r['status']]+=1;c.update(r['stats']);rows.append(dict(initial=u.state(),result=r))
    return dict(stats=dict(c),rows=rows,examples=examples)
if __name__=='__main__':
    r=experiment();write('g114_return.json',r);print(r['stats'],flush=True)
