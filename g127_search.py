"""Saturated two-return synthesis. Observer only."""
from g126_handshake import *
from pathlib import Path
from g119_period import maximum_ideal

def cover(spec):
    h=handshake(spec); pos={r['phase'] for r in h['rows']}; targets=set(h['requires_return']);g=nx.DiGraph();g.add_nodes_from(pos);mp=sorted(pos)
    for r in h['rows']:
        if r['clean']:g.add_edges_from((i,r['phase']) for i in {mp[s[1]//2] for s in r['consumed']}|{r['grandparents'][0][0]})
    reach=set(targets)
    for t in targets:reach|=nx.descendants(g,t)
    return dict(targets=sorted(targets),known_edges=sorted(g.edges()),reachable=sorted(reach),uncovered=sorted(pos-reach))

def make_specs(path):
    rng=random.Random(127001);seen=set();hist=Counter();rows=[]
    def emit(s,group):
        s=deepcopy(s);s['delays']=sorted(s['delays']);key=json.dumps(s,sort_keys=True)
        if key in seen:return
        seen.add(key);z=cover(s);hist[group,len(z['targets']),len(z['reachable'])]+=1
        if len(z['targets'])==2:rows.append(dict(group=group,spec=s,cover=z))
    base=read('g126_witness.json')['rows'][0]['spec']
    for sp in ('g','d'):
        for a,b in combinations(range(8),2):
            q=deepcopy(base);q[sp][a],q[sp][b]=q[sp][b],q[sp][a];emit(q,'single_return_neighbor')
    for _ in range(1000):
        q=deepcopy(base)
        for sp in ('g','d'):
            a,b=rng.sample(range(8),2);q[sp][a],q[sp][b]=q[sp][b],q[sp][a]
        emit(q,'single_return_neighbor')
    sat=[r['models'][0]['witness'] for r in read('g125_models.json')['rows']];controls=[]
    for i in range(12):
        o=[0]*4+[1]*4;rng.shuffle(o);c=extract(combine(sat[i],sat[(i+5)%len(sat)],o));controls.append(c);s=c['spec'];emit(s,'disjoint_control')
        for _ in range(60):
            q=deepcopy(s)
            for sp in ('g','d'):
                a,b=rng.sample(range(8),2);q[sp][a],q[sp][b]=q[sp][b],q[sp][a]
            emit(q,'composed_neighbor')
    raw=[list(map(int,l.split())) for l in Path(path).read_text().splitlines()];rng.shuffle(raw)
    for a in raw[:600]:
        order=['M']*4+['G']*2+['D']*2;rng.shuffle(order);mp=[i for i,k in enumerate(order) if k=='M'];s=dict(order=order,delays=[],scaffold=[])
        for sp,x in [('g',a[:4]),('d',a[4:8])]:
            tail=sorted(set(range(8))-set(x));rng.shuffle(tail);z=[];j=0
            for k in order:
                if k=='M':z.append(x[j]);j+=1
                elif k==sp.upper():z.extend([tail.pop(),tail.pop()])
            s[sp]=z
        slots=[(sp,x) for sp,xx in [('g',a[:4]),('d',a[4:8])] for x in xx]
        for choice in [()]+[(x,) for x in slots]+list(combinations(slots,2)):
            q=deepcopy(s);q['delays']=[[*x,1] for x in choice];z=cover(q)
            if z['targets']==sorted(mp[i] for i in a[8:]) and not z['uncovered']:
                emit(q,'abstract_cover');break
    return rows,controls,[[*k,v] for k,v in sorted(hist.items())]

def query(r):
    st,ev,m=build(r['spec']);s,names=encode(st,ev,m,False);s+='\n'+saturation(st,ev)+'\n'+conn_constraint(st);status,model=Solver().run(s,names,timeout=2000);out={**r,'status':status,'population':[len(a) for a in st]}
    if status=='sat':
        u,tr,c=materialize(st,ev,m,model);h,a,z=verify(c);assert len(h['requires_return'])==2 and a['directed_ann_outputs']==2 and connected(u);out.update(witness=c,routes=a,replay=repeat_fixed(c,128));t=fixed_transducer(u,tr,m);g=phase_graph(t);gain,ideal=maximum_ideal(g,t['weights']);assert gain==a['gain'];out['gain']=gain;out['phase_edges']=[[x,y,d['lag']] for x,y,d in g.edges(data=True)];out['ideal']=ideal
        if gain==0:out['quotient']=quotient(u,limit=4096,bound=128)
    return out

def experiment(path):
    rows,controls,hist=make_specs(path);stats=Counter();out=[];selected=[]
    for c in controls:
        u=clone(c['initial']);z=analyse(c['initial'],c['trace'],c['mapping']);assert z['stats']['directed_ann_outputs']==2;st,ev,m=build(c['spec']);s,names=encode(st,ev,m,False,pin=u);status,_=Solver().run(s+'\n'+saturation(st,ev),names,timeout=5000);assert status=='sat';stats['pinned_controls']+=1
    for group in sorted({r['group'] for r in rows}):
        for full in (True,False):
            rr=[r for r in rows if r['group']==group and (not r['cover']['uncovered'])==full];cap=70 if full else 16;selected.extend(rr[::max(1,(len(rr)+cap-1)//cap)])
    print('generated',len(rows),'selected',len(selected),'full',sum(not r['cover']['uncovered'] for r in selected),flush=True)
    for r in selected:stats['selected_'+r['group']]+=1
    with ProcessPoolExecutor(max_workers=4) as pool:
        for r in pool.map(query,selected,chunksize=1):
            out.append(r);stats[r['status']]+=1;stats['full_'+r['status']]+=not r['cover']['uncovered']
            if len(out)%25==0:print(len(out),dict(stats),flush=True)
    return dict(stats=dict(stats),generation=hist,eligible=len(rows),eligible_full=sum(not r['cover']['uncovered'] for r in rows),selected=len(selected),rows=out)
if __name__=='__main__':
    import sys
    r=experiment(sys.argv[1]);write('g127_search.json',r);print(r['stats'],flush=True)
