"""Extract periodic birth/consumption lineages and eliminate permanent scaffolds.
No changes to native rewrite rules."""
from g122_lifetimes import *
from g114_return import correspondence
from g107_frozen import project

def get_trace(cert):
    u=clone(cert['initial']);trace=cert['trace'];v=clone(u);events=[]
    for p in trace:
        n=v.next_id;v.rewrite(*p);events.append((tuple(p),list(range(n,v.next_id))))
    m={int(a):b for a,b in cert['mapping'].items()} if 'mapping' in cert else correspondence(u,v)
    assert verify_mapping(u,v,m);return u,v,events,m

def permanent(u,v,m):
    p=set(u.agents)&set(v.agents)
    while True:
        q={a for a in p if m[a] in p}
        if p==q:return p
        p=q

def strip(cert):
    u,v,events,m=get_trace(cert);p=permanent(u,v,m);a=project(u,p);b=clone(u);c=clone(a)
    assert set(u.active_pairs())==set(a.active_pairs())
    for pair,_ in events:
        assert set(b.active_pairs())==set(c.active_pairs());b.rewrite(*pair);c.rewrite(*pair)
        z=project(b,p);assert c.agents==z.agents and c.wires==z.wires and c.next_id==z.next_id
    reduced={x:y for x,y in m.items() if x not in p};assert verify_mapping(a,c,reduced)
    return dict(initial=a.state(),trace=[list(x) for x,_ in events],mapping=reduced,removed=sorted(p))

def extract(cert):
    u,v,events,m=get_trace(cert);per=permanent(u,v,m);inv={b:a for a,b in m.items()};dead={a:(i,j) for i,(p,_) in enumerate(events) for j,a in enumerate(p)};types=u.agents.copy();order=[];births={};j=0
    for i,(p,new) in enumerate(events):
        if new:
            order.append('M')
            for k,a in enumerate(new):
                sp='d' if k<2 else 'g';slot=(sp,2*j+k%2);births[slot]=(i,a);types[a]='delta' if sp=='d' else 'gamma'
            j+=1
        else:order.append('G' if types[p[0]]=='gamma' else 'D')
    byconsumer={};delays=[];lineages=[];initial_queues={};
    for s,(i,a) in births.items():
        cur=a;lag=0;visited=set();cohorts=[]
        while cur not in dead:
            assert cur not in visited and cur in inv;visited.add(cur);cur=inv[cur];cohorts.append(cur);lag+=1
        t,k=dead[cur];assert types[cur]==('gamma' if s[0]=='g' else 'delta');extra=lag-int(t<=i);assert extra>=0
        byconsumer[t,k]=s;initial_queues[s]=list(reversed(cohorts))
        if extra:delays.append([*s,extra])
        lineages.append(dict(slot=s,birth=i,death=t,lag=lag,extra=extra,initial_cohorts=initial_queues[s]))
    assert set(byconsumer)==set((i,j) for i in range(len(events)) for j in (0,1));assert set(u.agents)==per|{a for q in initial_queues.values() for a in q}
    assignments={'g':[],'d':[]}
    for i,k in enumerate(order):
        for j in (0,1):
            s=byconsumer[i,j];assignments[s[0]].append(s[1])
    sc=[u.agents[a] for a in sorted(per)];spec=dict(order=order,**assignments,delays=delays,scaffold=sc)
    perm=[sorted(per).index(m[a]) for a in sorted(per)]
    if perm!=list(range(len(per))):spec['scaffold_perm']=perm
    st,ev,mp=build(spec);assert [len(x) for x in st]==[len(u.agents)]+[len(u.agents)+sum(2 if k=='M' else -2 for k in order[:i+1]) for i in range(len(order))]
    # Map template labels to original trace labels via birth slot ages and fixed scaffolds.
    ids={};n=1
    for s in sorted(initial_queues):
        for a in initial_queues[s]:ids[n]=a;n+=1
    for a in sorted(per):ids[n]=a;n+=1
    initial=Universe(capacity=8192,fuel=1000000);initial.agents=st[0].copy();initial.next_id=max(initial.agents,default=0)+1;back={a:b for b,a in ids.items()}
    for x,y in u.wires.items():
        if x<y:initial.connect((back[x[0]],x[1]),(back[y[0]],y[1]))
    assert verify_mapping(initial,u,ids);w=clone(initial)
    for (p,new),(q,born) in zip(ev,events):
        assert set(ids[a] for a in p)==set(q);w.rewrite(*p);ids.update(zip(new,born))
    assert verify_mapping(w,v,{a:ids[a] for a in w.agents})
    assert verify_mapping(initial,w,mp)
    assert all(ids[mp[a]]==m[orig] for orig,a in back.items())
    return dict(spec=spec,lineages=lineages,permanent=sorted(per),initial=initial.state(),trace=[list(p) for p,_ in ev],mapping=mp)

def repeat_cert(cert,k):
    u,v,events,m=get_trace(cert);w=clone(u);ids={a:a for a in u.agents};trace=[]
    for _ in range(k):
        for p,born in events:
            q=tuple(sorted(ids[a] for a in p));n=w.next_id;w.rewrite(*q);trace.append(list(q));ids.update(zip(born,range(n,w.next_id)))
        ids={a:ids[b] for a,b in m.items()}
    assert verify_mapping(u,w,ids)
    return dict(initial=u.state(),trace=trace,mapping=ids)

def originals():
    for r in read('g115_certificates.json')['rows']:
        yield dict(initial=r['initial'],trace=[e['pair'] for e in r['period']])
    for r in read('g121_models.json')['rows']:
        yield from r['new_topologies']

def run_controls():
    rows=[];stats=Counter();s=Solver()
    for i,cert in enumerate(originals()):
        for k in (1,2,3):
            c=repeat_cert(cert,k);z=extract(c);u=clone(z['initial']);st,ev,m=build(z['spec']);status,_=s.run(*encode(st,ev,m,False,pin=u),timeout=5000);assert status=='sat'
            cf,_=s.run(*encode(st,ev,m,True,pin=u),timeout=5000);assert cf=='unsat';p=exact(phase_graph(transducer(u,z['trace'])),[2 if x=='M' else -2 for x in z['spec']['order']]);assert p['gain']==4*k
            rows.append(dict(index=i,multiplier=k,**z,compensation=p,pinned=status,cyclefree=cf));stats['controls']+=1;stats['phase_events']+=len(ev);stats['max_lag']=max(stats['max_lag'],max(x['lag'] for x in z['lineages']));stats['max_extra']=max(stats['max_extra'],max(x['extra'] for x in z['lineages']))
        print(i,dict(stats),flush=True)
    return dict(stats=dict(stats),rows=rows)
if __name__=='__main__':
    z=run_controls();write('g122_lineage.json',z);print(z['stats'])
