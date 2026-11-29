"""Permutation-valued native covers. No modifications to the founding kernel."""
import itertools,random,json
from collections import Counter
from g147_cover import setup,wires,clone
from g134_demo import mapped
from g136_cores import components
from genesis_kernel import Universe

def comp(p,q):return tuple(p[i] for i in q)
def inv(p):return tuple(p.index(i) for i in range(len(p)))
def lift(base,vs,d):
    u=Universe(capacity=100000,fuel=1000000);lab={(a,s):u.new_agent(t) for a,t in sorted(base.agents.items()) for s in range(d)}
    for ((a,p),(b,q)),v in zip(wires(base),vs):
        for s in range(d):u.connect((lab[a,s],p),(lab[b,v[s]],q))
    return u,lab

def sweep(base,tr,m,vs,d):
    u,lab=lift(base,vs,d);start=u.state();v=clone(base);steps=[]
    for a,b in tr:
        if v.agents[a]=='delta' and v.agents[b]=='gamma':a,b=b,a
        n=v.next_id;v.rewrite(a,b);pairs=[]
        for s in range(d):
            x=lab[a,s];y,j=u.wires[x,0];assert j==0 and y in [lab[b,t] for t in range(d)];pairs.append(tuple(sorted((x,y))))
        assert len(set(pairs))==d
        for s,p in enumerate(pairs):
            z=u.next_id;u.rewrite(*p);steps.append(p)
            for i in range(v.next_id-n):lab[n+i,s]=z+i
        for a0 in (a,b):
            for s in range(d):del lab[a0,s]
    end={(a,s):lab[b,s] for a,b in m.items() for s in range(d)};out=[]
    for (a,p),(b,q) in wires(base):
        back={end[b,s]:s for s in range(d)};z=[]
        for s in range(d):
            y,j=u.wires[end[a,s],p];assert j==q;z.append(back[y])
        out.append(tuple(z))
    return tuple(out),start,steps,u,end

def gauge(base,vs,d):
    I=tuple(range(d));adj={a:[] for a in base.agents}
    for ((a,p),(b,q)),v in zip(wires(base),vs):adj[a].append((b,v));adj[b].append((a,inv(v)))
    g={min(adj):I};todo=list(g)
    for a in todo:
        for b,v in adj[a]:
            if b not in g:g[b]=comp(v,g[a]);todo.append(b)
    assert len(g)==len(adj)
    out=tuple(comp(inv(g[b]),comp(v,g[a])) for ((a,p),(b,q)),v in zip(wires(base),vs))
    return out,g

def canonical(base,vs,d):
    v,g=gauge(base,vs,d);best=None;besth=None
    for h in itertools.permutations(range(d)):
        x=tuple(comp(inv(h),comp(p,h)) for p in v)
        if best is None or x<best:best=x;besth=h
    return best,{a:comp(p,besth) for a,p in g.items()}

def symbolic(base,tr,m,vs,d):
    """Independent permutation strand contraction; native kernel supplies only base geometry."""
    I=tuple(range(d));v=clone(base);tags=dict(zip(wires(v),vs));checks=0
    def orient(a,b,t):return (tuple(sorted((a,b))),t if a<b else inv(t))
    for a,b in tr:
        if v.agents[a]=='delta' and v.agents[b]=='gamma':a,b=b,a
        dead={a,b};bd={(x,i) for x in dead for i in (1,2)};k,t=orient((a,0),(b,0),I);t=tags[k] if (a,0)<(b,0) else inv(tags[k]);n=v.next_id
        adj={p:[] for p in bd};new={w:z for w,z in tags.items() if not any(x[0] in dead for x in w)}
        def add(x,y,z):adj.setdefault(x,[]).append((y,z));adj.setdefault(y,[]).append((x,inv(z)))
        for (x,y),z in tags.items():
            if x in bd or y in bd:add(x,y,z)
        if v.agents[a]!=v.agents[b]:
            for i,p in enumerate(((a,1),(a,2),(b,1),(b,2))):add(p,(n+i,0),inv(t) if i>=2 else I)
            for x,y in (((n,1),(n+2,1)),((n,2),(n+3,1)),((n+1,1),(n+2,2)),((n+1,2),(n+3,2))):new[tuple(sorted((x,y)))]=I
        else:
            for i,j in (((1,2),(2,1)) if v.agents[a]=='gamma' else ((1,1),(2,2))):add((a,i),(b,j),t)
        seen=set()
        for root in adj:
            if root in seen:continue
            stack=[root];pot={root:I}
            for x in stack:
                for y,z in adj[x]:
                    if y not in pot:pot[y]=comp(z,pot[x]);stack.append(y)
            seen.update(pot);ends=sorted(set(pot)-bd);assert len(ends)<=2
            if len(ends)==2:new[tuple(ends)]=comp(pot[ends[1]],inv(pot[ends[0]]))
        v.rewrite(a,b);assert set(new)==set(wires(v));tags=new;checks+=len(tags)
    out=[]
    for (a,p),(b,q) in wires(base):
        x,y=(m[a],p),(m[b],q);z=tags[tuple(sorted((x,y)))];out.append(z if x<y else inv(z))
    return tuple(out),checks

def monodromy(vs,d):
    I=tuple(range(d));G={I};todo=[I]
    for g in todo:
        for p in set(vs):
            x=comp(p,g)
            if x not in G:G.add(x);todo.append(x)
    deck=[h for h in itertools.permutations(range(d)) if all(comp(h,p)==comp(p,h) for p in vs)]
    return len(G),len({g[0] for g in G}),len(deck)

def witness(core,x,k,d):
    b,tr,m=setup(core);u,labels=lift(b,x,d);initial=u.state();startlabels=labels.copy();trace=[];y=x
    for _ in range(k):
        raw,st,steps,v,end=sweep(b,tr,m,y,d);local,lab=lift(b,y,d);ids={lab[a]:labels[a] for a in lab}
        for q in steps:
            p=tuple(sorted(ids[a] for a in q));n=u.next_id;rule=u.rewrite(*p);trace.append(p)
            if rule=='gamma-delta':z=max(ids)+1;ids.update({z+i:n+i for i in range(4)})
        y,g=canonical(b,raw,d);labels={(a,s):ids[end[a,g[a][s]]] for a in b.agents for s in range(d)}
        assert mapped(lift(b,y,d)[0],u,{lab[a]:labels[a] for a in lab})
    assert y==x;mp={startlabels[a]:labels[a] for a in labels};assert mapped(clone(initial),u,mp)
    return dict(initial=initial,trace=trace,mapping=mp)

def main():
    rng=random.Random(148);rows=[];reps=[]
    for c in json.load(open('g136_cores.json'))['rows']:
        b,tr,m=setup(c['core'])
        for d,mode in [(3,'cyclic'),(3,'symmetric'),(4,'cyclic')]:
            I=tuple(range(d));ps=list(itertools.permutations(range(d))) if mode=='symmetric' else [tuple((i+j)%d for i in range(d)) for j in range(d)]
            seen={};stats=Counter();examples={}
            for sample in range(12):
                x,_=canonical(b,tuple(rng.choice(ps) for _ in wires(b)),d);path=[];pos={}
                for j in range(64):
                    if x in pos:
                        orbit=path[pos[x]:];stats['resolved']+=1;stats['transient_steps']+=pos[x];stats['orbit_period_sum']+=len(orbit)
                        for y in orbit:seen[y]=len(orbit)
                        for y in orbit:
                            group,size,deck=monodromy(y,d)
                            if size==d:
                                key=(group,deck);old=examples.get(key)
                                if old is None or len(orbit)<old[1]:examples[key]=(y,len(orbit))
                        break
                    pos[x]=len(path);path.append(x);raw,_,_,v,_=sweep(b,tr,m,x,d);sym,n=symbolic(b,tr,m,x,d);assert raw==sym;stats['strand_checks']+=n;stats['native_steps']+=d*len(tr);stats['sweeps']+=1
                    x,_=canonical(b,raw,d);assert len(components(v))==len(components(lift(b,x,d)[0]))
                else:stats['unresolved']+=1
            for (group,deck),(x,k) in examples.items():reps.append(dict(id=c['id'],degree=d,mode=mode,group=group,deck=deck,voltage=x,period=k,witness=witness(c['core'],x,k,d)))
            rows.append(dict(id=c['id'],degree=d,mode=mode,stats=dict(stats),distinct_recurrent_patterns=len(seen),connected_representatives=len(examples)));print(rows[-1],flush=True)
            json.dump(dict(rows=rows,representatives=reps),open('g148_cover.json','w'),indent=2)
if __name__=='__main__':main()
