"""Class-resolved native SMT constraints and fresh lifetime experiments."""
from g129_lineage import *

def splice_classes(st,ev,kind):
    lines=[];groups=defaultdict(list)
    def add(x):lines.append('(assert '+x+')')
    for t,(p,birth) in enumerate(ev):
        if birth:continue
        a,b=p;ag=st[t];s=ag[a];outside=[x for x in ports(ag) if x[0] not in p];ps=ports(ag)
        for k,(i,j) in enumerate(((1,2),(2,1)) if s=='gamma' else ((1,1),(2,2))):
            x,y=(a,i),(b,j)
            def ext(z,di=False):return OR([edge(t,z,q) for q in outside if not di or sign(ag[z[0]],z[1])!=sign(ag[q[0]],q[1])])
            def free(z):return '(not '+OR([edge(t,z,q) for q in ps if q!=z])+')'
            sat=AND(ext(x),ext(y),OR([ext(x,True),ext(y,True)]))
            if kind=='open':
                o=f'open_{t}_{k}';lines.append(f'(declare-const {o} Bool)');add(f'(= {o} '+OR([AND(free(x),ext(y,True)),AND(free(y),ext(x,True))])+')');add(OR([o,sat]));groups[s].append(o)
            elif s!=kind:add(sat)
    if kind=='open':
        for vs in groups.values():add('((_ at-most 1) '+' '.join(vs)+')');add(OR(vs))
    return '\n'.join(lines)

def query(row):
    st,ev,m=build(row['spec']);kind=row['kind'];c=row.get('pin');u=clone(c['initial']) if c else None
    s,names=encode(st,ev,m,False,closed=kind!='open',pin=u);s+='\n'+budget(st,ev,2)+'\n'+splice_classes(st,ev,kind)
    status,model=Solver().run(s,names,timeout=3500);out={**row,'status':status,'population':[len(a) for a in st]}
    if status=='sat':
        u,tr,w=materialize(st,ev,m,model);l=period(w);assert l['M']==6 and l['R']==2 and l['sigma']==2
        if kind=='open':assert l['Q']==2 and l['X']==0
        else:assert l['closed'] and l['Q']==0 and l['X']==1 and l['groups'][str(sign(kind,0))]['X']==1
        a=analyse_defects(w);out.update(witness=w,ledger=l,lineage=a)
        if not c:assert a['stats']['entries']==2
        if not any(w['shedding']) and set(u.active_pairs())<=set(map(tuple,tr)):
            out['replay']=repeat_fixed(w,32)
            if a['gain']==0:out['quotient']=quotient(u,limit=4096,bound=128)
    return out

def controls():
    rows=[]
    for r in read('g128_catalogue.json')['pinned'][:4]:
        c=r['witness'];l=period(c);kind='gamma' if l['groups'][str(sign('gamma',0))]['X'] else 'delta';rows.append(dict(group='closed_control',spec=c['spec'],kind=kind,pin=c))
    cs=catalogue();openbase=[c for c in cs if period(c)['M']==2 and period(c)['Q']==2];sat=[r['models'][0]['witness'] for r in read('g125_models.json')['rows']]
    for i in range(4):
        a=combine(openbase[i],sat[i],[0,1]*4);c=extract(combine(a,sat[i+4],[0,0,1]*4));assert period(c)['Q']==2;rows.append(dict(group='open_control',spec=c['spec'],kind='open',pin=c))
    return rows

def generate():
    rng=random.Random(129003);prior=read('g128_catalogue.json')['rows'];full=[r for r in prior if not r['cover']['uncovered']];known={json.dumps(r['spec'],sort_keys=True) for r in prior};seen=set();rs=[]
    for r in rng.sample(full,32):
        s=deepcopy(r['spec']);h=handshake(s);mix={tuple(x) for z in h['rows'] for x in z['consumed']};slots=[(sp,i) for sp in ('g','d') for i in range(12) if (sp,i) not in mix];ds={(a,b):v for a,b,v in s['delays']}
        for x in rng.sample(slots,2):ds[x]=ds.get(x,0)+1
        s['delays']=[[*x,v] for x,v in sorted(ds.items())];k=json.dumps(s,sort_keys=True)
        if k in known or k in seen:continue
        seen.add(k);z=cover(s);assert len(z['targets'])==2 and not z['uncovered']
        for kind in ('gamma','delta','open'):rs.append(dict(group='delayed_ancestry',spec=s,kind=kind,cover=z))
    tested={json.dumps(r['spec'],sort_keys=True) for f in ('g128_search.json','g128_full.json') for r in read(f)['rows']};pool=[r for r in prior if r['cover']['uncovered'] and json.dumps(r['spec'],sort_keys=True) not in tested]
    for r in rng.sample(pool,12):
        for kind in ('gamma','delta','open'):rs.append(dict(group='incomplete_cover',spec=r['spec'],kind=kind,cover=r['cover']))
    return rs

def experiment():
    rows=[];stats=Counter();pins=[]
    for c in controls():
        z=query(c);assert z['status']=='sat';pins.append(z);stats['pinned_'+c['kind']]+=1
    rs=generate()
    with ProcessPoolExecutor(max_workers=4) as pool:
        for r in pool.map(query,rs,chunksize=1):
            rows.append(r);stats[r['kind']+'_'+r['status']]+=1;stats[r['group']+'_'+r['status']]+=1
            if len(rows)%12==0:print(len(rows),dict(stats),flush=True);write('g129_synthesis.json',dict(stats=dict(stats),pinned=pins,rows=rows))
    return dict(stats=dict(stats),pinned=pins,rows=rows)
if __name__=='__main__':
    z=experiment();write('g129_synthesis.json',z);print(z['stats'],flush=True)
