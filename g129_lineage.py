"""Sign-resolved defect lifetimes, terminal conservation and return ancestry."""
from g128_ledger import *
from collections import defaultdict

def catalogue():
    cs=list(read('g122_lineage.json')['rows'])+[r['unrestricted_witness'] for r in read('g122_near.json')['rows'] if r.get('unrestricted')=='sat']+[r['plain']['witness'] for r in read('g123_search.json')['rows'] if 'plain' in r]+[r['models'][0]['witness'] for r in read('g125_models.json')['rows']]+[r['certificate']['witness'] for r in read('g126_witness.json')['rows']]+[c for g,c in sources() if g=='composed']
    cs.append(read('g127_couple.json')['control']['witness'])
    return cs

def analyse_defects(c):
    u=clone(c['initial']);v=clone(u);T=len(c['trace']);h=nx.DiGraph();full=nx.DiGraph();births=[];outputs=[];ann=set();ret=[];sg={};local=[];stats=Counter()
    def defect_nodes(t,a):
        for w in edges(a):
            full.add_node((t,w))
            if not oriented(a,w):
                x=(t,w);h.add_node(x);sg[x]=sign(a.agents[w[0][0]],w[0][1])
    for t,p in enumerate(c['trace']):
        w,z=transition(v,p);defect_nodes(t,v);defect_nodes(t+1,w);pr=z['principal'];full.add_edge((t,pr),('P',t));isann=z['rule']!='gamma-delta'
        if isann:ann.add(t)
        orig=defaultdict(list)
        for a,b in z['routes'].items():
            if b is not None:full.add_edge((t,a),(t+1,b));orig[b].append(a)
            x=(t,a)
            if x not in sg:continue
            if a==pr:y=('A',t);assert isann
            elif b is None:y=('L',t,a)
            elif oriented(w,b):y=('R',t,b);assert isann
            elif sg[t+1,b]!=sg[x]:y=('X',t,a);assert isann
            else:y=(t+1,b)
            h.add_edge(x,y)
            if y not in sg:sg[y]=sg[x]
            else:assert sg[y]==sg[x],(t,z["rule"],a,b,sg[y],sg[x],v.state(),w.state())
        if isann:
            for b in sorted(z['outputs']):
                x=(t+1,b)
                if oriented(w,b):ret.append((t,b));assert h.in_degree(('R',t,b))>=1
                else:
                    outputs.append((t,x))
                    if not h.in_degree(x):births.append((t,x))
            _,a=ledger_step(v,p);local.append(dict(phase=t,**a))
            assert sum(j==t for j,x in births)==a['B']
        else:
            assert all(h.in_degree((t+1,b))==1 for b in edges(w) if not oriented(w,b))
        v=w
    m={int(a):b for a,b in c['mapping'].items()};assert verify_mapping(u,v,m);back={b:a for a,b in m.items()}
    for w in edges(v):
        q=tuple(sorted((back[a],i) for a,i in w));full.add_edge((T,w),(0,q))
        if (T,w) in sg:h.add_edge((T,w),(0,q));assert sg[T,w]==sg[0,q]
    assert max(dict(h.out_degree()).values(),default=0)<=1
    def fate(graph,x):
        seen=set();path=[]
        while x not in seen:
            seen.add(x);path.append(x);ys=list(graph.successors(x))
            if not ys:return x,path
            x=ys[0]
        return ('C',),path
    rootset={x for _,x in births};assert rootset=={x for x in h if h.in_degree(x)==0}
    terminals=[x for x in h if h.out_degree(x)==0];assert all(x[0] in ('A','R','L','X') for x in terminals)
    assert {x[1] for x in terminals if x[0]=='A'}==ann
    assert {(x[1],x[2]) for x in terminals if x[0]=='R'}==set(ret)
    groups={};rows=[];dag=nx.DiGraph();dag.add_nodes_from(ann)
    for s in (-1,1):
        nodes=[x for x in h if sg[x]==s];roots=[x for x in nodes if not h.in_degree(x)];sinks=[x for x in terminals if sg[x]==s];merges=sum(max(0,h.in_degree(x)-1) for x in nodes);loss=sum(x[0] in ('L','X') for x in sinks);A=sum(x[0]=='A' for x in sinks);R=sum(x[0]=='R' for x in sinks);X=sum(a['X'] for a in local if a['s']==-s);assert len(roots)==A+R+loss+merges;assert X==loss+merges
        groups[str(s)]=dict(births=len(roots),principal=A,returns=R,loss=loss,merges=merges,X=X,nodes=len(nodes))
    for t,x in births:
        y,path=fate(h,x);rows.append(dict(phase=t,wire=x[1],sign=sg[x],sink=y[0],target=y[1] if len(y)>1 else None,steps=len(path)))
    # Causal edges end at consumed principals, never at a mere auxiliary transfer.
    entry_arcs=[]
    for t,x in outputs:
        y,_=fate(full,x)
        if y[0]=='P':
            if y[1] in ann:dag.add_edge(t,y[1])
            else:entry_arcs.append((t,y[1]))
    directed=[];pos=set(range(T))-ann
    for t,b in ret:
        y,path=fate(full,(t+1,b));target=y[1] if y[0]=='P' else None;directed.append(dict(phase=t,wire=b,target=target,defect_crossings=sum(x in sg for x in path)))
    actual=analyse(c['initial'],c['trace'],m);g=nx.DiGraph();g.add_nodes_from(range(T));g.add_edges_from(actual['phase_edges']);covered={a for a in ann if any(nx.has_path(g,a,j) for j in pos)};U=len({j for i,j in actual['directed_to_mixed']});R=len(ret);tight=U==R
    if tight:
        assert len({d['target'] for d in directed})==R and all(d['target'] in pos and d['defect_crossings']==0 for d in directed)
        # Treat the unique return entry as a terminal, not as a causal edge
        # to the annihilation that happens to transport the marked wire.
        entry_arcs += [(d['phase'],d['target']) for d in directed]
        assert set(dag.edges)=={(a,b) for a,b in g.edges if a in ann and b in ann}
        assert set(entry_arcs)=={(a,b) for a,b in g.edges if a in ann and b in pos}
        gates={a for a,b in entry_arcs};pred=set(gates)
        for t in gates:pred|=nx.ancestors(dag,t)
        assert pred==covered,(pred,covered,actual)
    for r in rows:stats['birth_'+r['sink']]+=1
    stats.update(defect_nodes=len(h),births=len(births),merges=sum(x['merges'] for x in groups.values()),loss=sum(x['loss'] for x in groups.values()),ann=len(ann),returns=R,entries=U,covered_ann=len(covered),stranded_ann=len(ann-covered),tight=tight,events=T)
    assert actual['stats']['gain']>=2*len(ann-covered)
    return dict(stats=dict(stats),groups=groups,birth_routes=rows,directed_returns=directed,ann_graph=sorted(dag.edges),defect_entry_arcs=sorted(set(entry_arcs)),covered=sorted(covered),stranded=sorted(ann-covered),gain=actual['stats']['gain'],local=local)

def experiment():
    rows=[];stats=Counter();hist=Counter()
    for i,c in enumerate(catalogue()):
        r=analyse_defects(c);rows.append(dict(index=i,**r));stats.update(r['stats']);hist[r['stats']['returns'],r['stats']['entries'],r['stats']['stranded_ann']]+=1
    return dict(stats=dict(stats)|dict(records=len(rows)),hist=[[*k,v] for k,v in sorted(hist.items())],rows=rows)
if __name__=='__main__':
    z=experiment();write('g129_lineage.json',z);print(z['stats'],z['hist'],flush=True)
