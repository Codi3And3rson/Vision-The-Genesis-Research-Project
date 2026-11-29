"""Twelve-event slack synthesis, with seeded rather than exhaustive sampling."""
from g127_search import *
from g127_couple import certify

def info(g,d):
    n=len(g);good=[];parents=[]
    for j in range(n):
        gp=g[d[j]//2];dp=d[g[j]//2];good.append(gp//2==dp//2 and g[j]%2==gp%2 and d[j]%2==dp%2);parents.append({g[j]//2,d[j]//2,gp//2})
    entry={j for j in range(n) if not good[j]};reach=set(entry)
    while True:
        old=len(reach);reach|={j for j in range(n) if good[j] and parents[j]&reach}
        if len(reach)==old:return entry,reach

def abstract(attempts=200000,cap=120):
    rng=random.Random(128003);stats=Counter();seen=set();rows=[]
    for i in range(attempts):
        if i%120==0:g=rng.sample(range(12),6);d=rng.sample(range(12),6);e,r=info(g,d)
        q=g.copy();p=d.copy();x=rng.choice((q,p));a=rng.randrange(6);b=rng.randrange(12)
        if b in x:k=x.index(b);x[a],x[k]=x[k],x[a]
        else:x[a]=b
        f,s=info(q,p);stats['proposals']+=1
        cost=lambda e,r:abs(len(e)-2)*4+6-len(r)
        if cost(f,s)<=cost(e,r) or rng.random()<.07:g,d,e,r=q,p,f,s
        if len(f)==2 and len(s)==6:
            key=tuple(q+p);stats['full_cover_hits']+=1
            if key not in seen:
                seen.add(key);rows.append(dict(g=q,d=p,entries=sorted(f),lags=[1]*12))
                if len(rows)>=cap:break
    stats['unique_full_cover']=len(rows);return rows,dict(stats)

def to_spec(row,rng):
    best=None
    for _ in range(12):
        order=['M']*6+['G']*3+['D']*3;rng.shuffle(order);mp=[i for i,k in enumerate(order) if k=='M'];s=dict(order=order,delays=[],scaffold=[])
        for sp in ('g','d'):
            x=row[sp];tail=sorted(set(range(12))-set(x));rng.shuffle(tail);z=[];j=0
            for k in order:
                if k=='M':z.append(x[j]);j+=1
                elif k==sp.upper():z.extend([tail.pop(),tail.pop()])
            s[sp]=z
            for j,a in enumerate(x):
                if mp[j]>mp[a//2]:s['delays'].append([sp,a,1])
        n=len(build(s)[0][0])
        if best is None or n<best[0]:best=(n,s)
    return best[1]

def sources():
    c=read('g126_witness.json')['rows'][0]['certificate']['witness'];sat=[r['models'][0]['witness'] for r in read('g125_models.json')['rows']];rng=random.Random(128001)
    for i in range(8):
        o=[0]*8+[1]*4;rng.shuffle(o);yield 'composed',extract(combine(c,sat[i],o))
    for r in read('g123_search.json')['rows']:
        if len(r['spec']['order'])==12 and 'plain' in r and r['plain']['status']=='sat':yield 'inherited',extract(r['plain']['witness'])

def generate():
    rng=random.Random(128002);seen=set();rows=[];hist=Counter();controls=[]
    def emit(s,group):
        s=deepcopy(s);s['delays']=sorted(s['delays']);key=json.dumps(s,sort_keys=True)
        if key in seen:return
        seen.add(key);z=cover(s);n=len(z['targets']);k=len(z['reachable']);hist[group,n,k]+=1
        if n==2:rows.append(dict(group=group,spec=s,cover=z))
    for group,c in sources():
        s=c['spec'];emit(s,group)
        if group=='composed':controls.append(c)
        for sp in ('g','d'):
            for a,b in combinations(range(12),2):
                q=deepcopy(s);q[sp][a],q[sp][b]=q[sp][b],q[sp][a];emit(q,group+'_single_swap')
        for _ in range(120):
            q=deepcopy(s)
            for sp in ('g','d'):
                a,b=rng.sample(range(12),2);q[sp][a],q[sp][b]=q[sp][b],q[sp][a]
            if rng.randrange(3)==0:
                ds={(a,b):v for a,b,v in q['delays']};slot=(rng.choice(('g','d')),rng.randrange(12));ds[slot]=ds.get(slot,0)+1;q['delays']=[[*x,v] for x,v in ds.items()]
            emit(q,group+'_double_swap')
    ar,ps=abstract()
    for row in ar:
        s=to_spec(row,rng);assert len(cover(s)['targets'])==2 and not cover(s)['uncovered'];emit(s,'abstract_cover')
    return rows,controls,[[*k,v] for k,v in sorted(hist.items())],ps,ar

def query(r):
    st,ev,m=build(r['spec']);s,names=encode(st,ev,m,False);s+='\n'+budget(st,ev,2);status,model=Solver().run(s,names,timeout=2500);out={**r,'status':status,'population':[len(a) for a in st]}
    if status=='sat':
        u,tr,c=materialize(st,ev,m,model);h,a,z=verify(c);assert len(h['requires_return'])==2 and a['directed_ann_outputs']==2;out.update(witness=c,routes=a,connected=connected(u));
        if not any(c['shedding']) and set(u.active_pairs())<=set(map(tuple,tr)):out['certificate']=certify(c,32)
        if a['gain']==0 and 'certificate' in out:out['quotient']=quotient(u,limit=4096,bound=128)
    return out

def experiment():
    rows,controls,hist,ps,ar=generate();stats=Counter();selected=[];pinned=[]
    for c in controls:
        u=clone(c['initial']);a=analyse(c['initial'],c['trace'],c['mapping']);assert a['stats']['directed_ann_outputs']==2;st,ev,m=build(c['spec']);s,names=encode(st,ev,m,False,pin=u);z,_=Solver().run(s+'\n'+budget(st,ev,2),names,timeout=5000);assert z=='sat';pinned.append(dict(witness=c,routes=a['stats'],status=z,replay=repeat_fixed(c,16)))
    for group in sorted({r['group'] for r in rows}):
        for full in (True,False):
            rr=[r for r in rows if r['group']==group and (not r['cover']['uncovered'])==full];cap=40 if full else 12
            selected.extend(rr[::max(1,(len(rr)+cap-1)//cap)])
    print('eligible',len(rows),'full',sum(not r['cover']['uncovered'] for r in rows),'selected',len(selected), 'phase',ps,flush=True)
    write('g128_catalogue.json',dict(generation=hist,phase=ps,abstract=ar,rows=rows,pinned=pinned,selected=selected))
    out=[]
    with ProcessPoolExecutor(max_workers=4) as pool:
        for r in pool.map(query,selected,chunksize=1):
            out.append(r);stats[r['status']]+=1;stats['full_'+r['status']]+=not r['cover']['uncovered']
            if len(out)%10==0:print(len(out),dict(stats),flush=True);write('g128_search.json',dict(stats=dict(stats),rows=out))
    return dict(stats=dict(stats),rows=out)
if __name__=='__main__':
    r=experiment();write('g128_search.json',r);print(r['stats'],flush=True)
