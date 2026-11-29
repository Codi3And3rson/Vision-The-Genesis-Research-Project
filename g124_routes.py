"""Polarity-resolved wire routing, independently checked against native rewrites."""
from g123_flow import *
from g107_cycles import splice
from g103_polarity import sign

def edges(u):return {tuple(sorted((x,y))) for x,y in u.wires.items()}
def oriented(u,w):return sign(u.agents[w[0][0]],w[0][1])!=sign(u.agents[w[1][0]],w[1][1])

def transition(u,p):
    p=tuple(sorted(p));a,b=p;dead=set(p);old=edges(u);v=clone(u);n=v.next_id;rule=v.rewrite(*p);new=edges(v)
    routes={w:None for w in old};origins={w:[] for w in new};births=set();outputs=set();components=[]
    for w in old:
        if not any(x[0] in dead for x in w):routes[w]=w;origins[w]=[w]
    principal=tuple(sorted(((a,0),(b,0))));assert principal in old
    if rule=='gamma-delta':
        if u.agents[a]=='delta':a,b=b,a
        m=dict(zip(((a,1),(a,2),(b,1),(b,2)),((i,0) for i in range(n,n+4))))
        for w in old-{principal}:
            if any(x[0] in dead for x in w):
                z=tuple(sorted(m.get(x,x) for x in w));assert z in new;routes[w]=z;origins[z]=[w];outputs.add(z);assert oriented(u,w)==oriented(v,z)
        births=new-set(z for z in routes.values() if z is not None);assert len(births)==4 and all(oriented(v,z) for z in births);outputs|=births
        assert sum(oriented(v,w) for w in new)-sum(oriented(u,w) for w in old)==3
    else:
        assert rule in ('gamma-gamma','delta-delta');bd={(x,i) for x in dead for i in (1,2)}
        h=nx.MultiGraph();h.add_nodes_from(bd)
        for w in old-{principal}:
            if any(x in bd for x in w):h.add_edge(*w,old=w)
        for i,j in (((1,2),(2,1)) if rule=='gamma-gamma' else ((1,1),(2,2))):h.add_edge((a,i),(b,j),old=None)
        for c in nx.connected_components(h):
            ws=[d['old'] for _,_,d in h.subgraph(c).edges(data=True) if d['old'] is not None];ends=tuple(sorted(c-bd));z=ends if len(ends)==2 else None
            d=sum(oriented(u,w) for w in ws);r=int(z is not None and oriented(v,z));s=sum(data['old'] is None for _,_,data in h.subgraph(c).edges(data=True));assert s>=1 and d<=2 and d-r>=0 and d-r<=2*(s-r)
            if z is not None:
                assert z in new;outputs.add(z);origins[z]=ws
                for w in ws:routes[w]=z
                if r:assert d==1
                else:assert d in (0,2)
            components.append(dict(splices=s,directed_inputs=d,directed_output=r,ends=ends))
        assert outputs==set(splice(u,p));loss=sum(oriented(u,w) for w in old)-sum(oriented(v,w) for w in new);r=sum(oriented(v,w) for w in outputs);assert 0<=loss<=4-2*r
    assert all(origins[w] or w in births for w in new)
    assert all(routes[w] is None or w in origins[routes[w]] for w in old)
    return v,dict(rule=rule,principal=principal,routes=routes,outputs=outputs,births=births,components=components)

def analyse(initial,trace,mapping=None):
    u=clone(initial);v=u;T=len(trace);h=nx.DiGraph();out=[];stats=Counter();event_kind=[];prefix=[];clean=not passive(u)[0] and not mixed_cycle(u)
    for t,p in enumerate(trace):
        w,z=transition(v,p);kind=z['rule'];event_kind.append(kind);h.add_nodes_from((t,e) for e in edges(v));h.add_node(('event',t));h.add_edge((t,z['principal']),('event',t));stats['events']+=1;stats[kind]+=1
        for a,b in z['routes'].items():
            if b is not None:h.add_edge((t,a),(t+1,b))
        for e in z['outputs']:
            d=oriented(w,e);out.append((t,e,d));stats['output_'+('mixed' if kind=='gamma-delta' else 'ann')]+=1
            if kind!='gamma-delta' and d:stats['directed_ann_outputs']+=1
        if kind!='gamma-delta':
            stats['ann_directed_loss']+=sum(oriented(v,e) for e in edges(v))-sum(oriented(w,e) for e in edges(w));stats['ann_components']+=len(z['components']);stats['ann_directed_events']+=any(oriented(w,e) for e in z['outputs'])
        clean=clean and not passive(w)[0] and not mixed_cycle(w);prefix.append(clean);v=w
    h.add_nodes_from((T,e) for e in edges(v))
    if mapping is not None:
        m={int(a):b for a,b in mapping.items()};assert verify_mapping(u,v,m);back={b:a for a,b in m.items()}
        for e in edges(v):h.add_edge((T,e),(0,tuple(sorted((back[a],j) for a,j in e))))
        assert stats['ann_directed_loss']==3*stats['gamma-delta'];assert 2*stats['directed_ann_outputs']<=stats['gamma-delta']
    assert max(dict(h.out_degree()).values(),default=0)<=1
    def sink(x):
        seen=set()
        while x not in seen:
            if x[0]=='event':return x[1]
            seen.add(x);ys=list(h.successors(x))
            if not ys:return None
            x=ys[0]
        return None
    phase=nx.DiGraph();phase.add_nodes_from(range(T));ann_to_mixed=[];directed_to_mixed=[];records=[]
    for t,e,d in out:
        q=sink((t+1,e));records.append([t,e,d,q]);
        if q is None:continue
        phase.add_edge(t,q)
        if event_kind[t]!='gamma-delta' and event_kind[q]=='gamma-delta':
            ann_to_mixed.append((t,q));stats['ann_output_to_mixed']+=1
            if d:directed_to_mixed.append((t,q));stats['directed_ann_output_to_mixed']+=1
            if mapping is None and prefix[q]:stats['clean_ann_output_to_mixed']+=1
    # Every ann-to-mixed route must include a last annihilation producing a directed output.
    assert bool(ann_to_mixed)==bool(directed_to_mixed)
    if mapping is not None:
        tr=fixed_transducer(u,trace,m);g=phase_graph(tr);assert set(phase.edges())==set(g.edges());gain=exact(g,tr['weights'])['gain'];stats['gain']=gain
        assert not ann_to_mixed or gain>=0
        if not ann_to_mixed:assert gain==2*stats['gamma-delta']
        pos={i for i,k in enumerate(event_kind) if k=='gamma-delta'};neg=set(range(T))-pos
        targets={b for a,b in ann_to_mixed};directed_targets={b for a,b in directed_to_mixed};assert targets==directed_targets
        assert len(targets)<=stats['directed_ann_outputs']<=len(pos)//2
        mg=g.subgraph(pos);scc=list(nx.strongly_connected_components(mg));source=[s for s in scc if all(a in s for b in s for a in mg.predecessors(b))];uncovered={i for i in pos if not any(nx.has_path(g,j,i) for j in neg)}
        assert all(a in uncovered for a,b in g.edges() if b in uncovered);assert gain>=2*len(uncovered)
        stats['mixed_source_sccs']=len(source);stats['unfed_source_sccs']=sum(not s&targets for s in source);stats['uncompensated_mixed_phases']=len(uncovered);stats['directly_fed_mixed_phases']=len(targets)
        assert gain>0 or len(source)<=stats['directed_ann_outputs']
    else:
        c=Raw(u)
        for p in trace:c.step(tuple(p))
        assert set(phase.edges())=={(a,b) for b,ps in enumerate(c.parents) for a in ps}
    return dict(stats=dict(stats),ann_to_mixed=sorted(set(ann_to_mixed)),directed_to_mixed=sorted(set(directed_to_mixed)),phase_edges=sorted(phase.edges()),records=records,terminal=v.state())

def experiment():
    stats=Counter();groups={};examples={};rows=[]
    periodic=read('g122_lineage.json')['rows']+[extract(r['unrestricted_witness']) for r in read('g122_near.json')['rows'] if r.get('unrestricted')=='sat']+[r['plain']['witness'] for r in read('g123_search.json')['rows'] if 'plain' in r]
    finite=[('g118',r) for r in read('g118_survey.json')['rows']]+[('g120',r) for r in read('g120_native.json')['rows']]
    for group,rs in [('periodic',periodic),('g118',[r for g,r in finite if g=='g118']),('g120',[r for g,r in finite if g=='g120'])]:
        c=Counter()
        for i,r in enumerate(rs):
            tr=r['trace'] if group=='periodic' else r['path']['trace'];m=r['mapping'] if group=='periodic' else None;z=analyse(r['initial'],tr,m);c.update(z['stats']);c['roots']+=1;c['roots_with_return']+=bool(z['ann_to_mixed']);c['roots_with_clean_return']+=z['stats'].get('clean_ann_output_to_mixed',0)>0
            rows.append(dict(group=group,index=i,stats=z['stats'],ann_to_mixed=z['ann_to_mixed'],directed_to_mixed=z['directed_to_mixed']))
            if z['ann_to_mixed'] and (group not in examples or len(tr)<len(examples[group]['trace'])):examples[group]=dict(initial=r['initial'],trace=tr,**z)
            if z['stats'].get('clean_ann_output_to_mixed') and ('clean' not in examples or len(tr)<len(examples['clean']['trace'])):examples['clean']=dict(initial=r['initial'],trace=tr,**z)
        groups[group]=dict(c);print(group,dict(c),flush=True)
    return dict(groups=groups,rows=rows,examples=examples)
if __name__=='__main__':write('g124_routes.json',experiment())
