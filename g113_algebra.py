"""Simultaneous binary patch algebra; no native rewrite calls in predict."""
from g112_exchange import *
from itertools import combinations, permutations

def predict(u,ps):
    ps=tuple(sorted(tuple(sorted(p)) for p in ps));dead={a for p in ps for a in p}
    assert len(dead)==2*len(ps) and set(ps)<=set(u.active_pairs())
    assert set(u.agents.values())<= {'gamma','delta'}
    v=project(u,dead);graph=nx.Graph();boundary={(a,i) for a in dead for i in (1,2)};graph.add_nodes_from(boundary)
    for x in boundary:
        if x in u.wires:graph.add_edge(x,u.wires[x])
    births={}
    for a,b in ps:
        k,l=u.agents[a],u.agents[b]
        if k==l:
            for i,j in ((1,2),(2,1)) if k=='gamma' else ((1,1),(2,2)):graph.add_edge((a,i),(b,j))
        else:
            if k=='delta':a,b=b,a
            p,q,r,s=[v.new_agent(t) for t in ('delta','delta','gamma','gamma')];births[tuple(sorted((a,b)))]=(p,q,r,s)
            for old,new in zip(((a,1),(a,2),(b,1),(b,2)),(p,q,r,s)):graph.add_edge(old,(new,0))
            for x,y in (((p,1),(r,1)),((p,2),(s,1)),((q,1),(r,2)),((q,2),(s,2))):v.connect(x,y)
    for comp in nx.connected_components(graph):
        ends=sorted(comp-boundary);assert len(ends)<=2
        if len(ends)==2:v.connect(*ends)
    v.validate();return v,births

def obstruction(v):
    groups={}
    for a in v.agents:
        x=a;path=[];pos={}
        while True:
            if x in pos:reason=('cycle',tuple(sorted(path[pos[x]:])));break
            pos[x]=len(path);path.append(x);q=v.wires.get((x,0))
            if q is None:reason=('free',(x,));break
            if q[1]==0:reason=None;break
            x=q[0]
        if reason is not None:groups.setdefault(reason,[]).append(a)
    assert set(a for g in groups.values() for a in g)==passive(v)[0]
    return [dict(kind=k,vertices=list(xs),basin=sorted(ys)) for (k,xs),ys in sorted(groups.items())]

def native(u,ps,pred,births):
    v=clone(u);mapping={a:a for a in pred.agents if a in u.agents};loss=[]
    for p in ps:
        start=v.next_id;v.rewrite(*p)
        for a,b in zip(births.get(tuple(sorted(p)),()),range(start,start+4)):mapping[a]=b
        loss.append(len(passive(v)[0]))
    assert {mapping[a]:k for a,k in pred.agents.items()}==v.agents
    assert {(mapping[a],i):(mapping[b],j) for (a,i),(b,j) in pred.wires.items()}==v.wires
    assert loss==sorted(loss) and (not loss or loss[-1]==len(passive(pred)[0]))
    return loss

def subsets(ps):
    for k in range(1,len(ps)+1):yield from combinations(ps,k)

def survey():
    from g111_validate import records
    c=Counter();examples={};rows=[]
    sources=[(name,i,r) for name,i,r in records() if len(r['initial']['agents'])<=4 or i%5==0]
    sources += [('target',i,r) for i,r in enumerate(read('g112_target.json')['rows']) if i%5==0]
    for name,i,r in sources:
        u=clone(r['initial']);ps=u.active_pairs()
        if len(ps)<2:continue
        c['roots']+=1;bad=[];safe=[];minimal=[];results={}
        for b in subsets(ps):
            v,births=predict(u,b);f=obstruction(v);w=sum(len(x['basin']) for x in f);key=frozenset(b);c['batches']+=1
            typ='mixed' if all(u.agents[a]!=u.agents[z] for a,z in b) else 'ann' if all(u.agents[a]==u.agents[z] for a,z in b) else 'hybrid'
            c[typ+'_batches']+=1;c['positive' if w else 'safe']+=1
            orders=list(permutations(b)) if len(b)<=3 else [b,b[::-1]]
            for order in orders:
                loss=native(u,order,v,births);c['orders']+=1;c['native_steps']+=len(b)
                if not w:assert not any(loss)
            assert not (not w and any(x<=key for x in bad))
            if w:
                bad.append(key)
                if not any(x<key for x in bad):
                    minimal.append(b);c['minimal_'+str(len(b))]+=1;c['minimal_'+typ]+=1
                    tag=typ+'_'+str(len(b))
                    if tag not in examples or len(u.agents)<len(examples[tag]['initial']['agents']):examples[tag]=dict(initial=u.state(),batch=b,terminal=v.state(),obstructions=f)
            else:safe.append(key)
            results[key]=w
        assert all(bool(w)==any(frozenset(b)<=key for b in minimal) for key,w in results.items())
        maximal=[b for b in safe if not any(b<x for x in safe)]
        c['maximal_safe']+=len(maximal);c['roots_with_cooperative_safe']+=any(len(b)>1 for b in maximal)
        if any(len(b)>1 for b in minimal):rows.append(dict(source=name,index=i,minimal=[list(b) for b in minimal]))
    return dict(stats=dict(c),examples=examples,rows=rows)
if __name__=='__main__':
    r=survey();write('g113_algebra.json',r);print(r['stats'],flush=True)
