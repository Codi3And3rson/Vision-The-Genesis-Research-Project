"""Composition-derived phase search, then native integer timing realization."""
from g131_shapes import *
from g131_realize import select
from g130_timing import solve_lags,reorder
from g130_verify_routes import compare
from g127_couple import certify
from g126_combine import combine,connected
from g128_ledger import period
from concurrent.futures import ProcessPoolExecutor

def grouped(c):
    s=extract(c)['spec'];o=s['order'];q=dict(order=sorted(o,key='MGD'.index),delays=[],scaffold=[])
    for sp in ('g','d'):
        j=0;m=[];a=[]
        for k in o:
            if k=='M':m.append(s[sp][j]);j+=1
            elif k==sp.upper():a+=s[sp][j:j+2];j+=2
        q[sp]=m+a
    return q

def seeds():
    a=read('g126_witness.json')['rows'][0]['certificate']['witness'];b=next(r['witness'] for r in read('g131_closed.json')['rows'] if 'witness' in r);c=next(iter(next(r['new_topologies'] for r in read('g121_models.json')['rows'] if r['new_topologies'])));d=read('g125_models.json')['rows'][0]['models'][0]['witness']
    for name,x,y in [('A_return_plain',a,c),('A_return_saturated',a,d),('B_two_returns',a,a),('B_closed_plain',b,c),('B_closed_saturated',b,d)]:
        w=combine(x,y,[0]*len(x['trace'])+[1]*len(y['trace']));q=grouped(w);z=shape(q);assert z;yield name,q,w,z

def fast_shape(s):
    M=s['order'].count('M');N=2*M;n=M//2;# integer origin 4M*species+2*birth_slot+aux_index
    c=[s['g'],s['d']];term={};splice={};side=4*M
    for sp in range(2):
        for j,v in enumerate(c[sp]):
            t=(1-sp)*side+2*c[1-sp][v//2]+v%2
            event=j if j<M else M+sp*n+(j-M)//2
            term[t]=event
        for j in range(M,N,2):
            for i in range(2):
                x=sp*side+2*c[sp][j]+i;y=sp*side+2*c[sp][j+1]+(1-i if sp==0 else i);splice[x]=y;splice[y]=x
    assert len(term)==2*N and len(splice)==4*M and not term.keys()&splice.keys()
    def bp(x):
        sp,v=divmod(x,side);j,k=divmod(v,4);a,b=divmod(k,2);return (1-sp)*side+4*j+2*b+a
    seen=set();lens=[0]*N
    for x,e in term.items():
        if x in seen:continue
        y=bp(x);l=0
        while y not in term:y=bp(splice[y]);l+=1
        if term[y]!=e:return None
        seen.add(x);seen.add(y);lens[e]=l
    return lens

def search(seed):
    name,s,w,z=seed;M=s['order'].count('M');U=1 if M==6 else 2;N=2*M;moves=[(sp,i,j) for sp in ('g','d') for i,j in combinations(range(N),2)];seen=set();rows=[];stats=Counter();hist=Counter()
    def check(q,depth):
        k=tuple(q['g']+q['d']);
        if k in seen:return
        seen.add(k);stats[f'depth_{depth}']+=1;ls=fast_shape(q)
        if ls is None:return
        stats['phase_valid']+=1
        if sum(l>0 for l in ls[:M])!=U:return
        r=shape(q);assert r and [v for _,v in r['lengths']]==ls
        stats['target_entries']+=1;hist[r['gain'],r['covered_creation'],r['covered_ann']]+=1
        rows.append(dict(spec=deepcopy(q),result=r,depth=depth,seed=name))
    def change(q,m):
        sp,i,j=m;q[sp][i],q[sp][j]=q[sp][j],q[sp][i]
    check(s,0)
    for i,m in enumerate(moves):
        q=deepcopy(s);change(q,m);check(q,1)
        for j in range(i+1,len(moves)):
            v=deepcopy(q);change(v,moves[j]);check(v,2)
    return dict(name=name,stats=dict(stats),hist=[[*k,v] for k,v in sorted(hist.items())],rows=rows,control=dict(spec=s,witness=w,result=z))

def realize(task):
    row,o,closed=task;q=reorder(row['spec'],o);r=solve_lags(q,wind=not closed)
    if not closed and 'spec' not in r:r=solve_lags(q,wind=True,signflip=True)
    out=dict(source=row['seed'],phase_result=row['result'],order=o,closed=closed,timing_status=r['status'])
    if 'spec' not in r:return out
    s=r['spec'];st,ev,m=build(s);base,names=encode(st,ev,m,False,closed=closed);out['spec']=s;status,model=Solver().run(base,names,timeout=3500);out['native_status']=status
    if status=='sat':
        u,tr,c=materialize(st,ev,m,model);z=shape(s);l=period(c);a=analyse_defects(c);assert a['gain']==z['gain'];assert a['stats']['entries']==len(z['entries']);assert not any(c['shedding']);out.update(witness=c,ledger=l,connected=connected(u),replay=repeat_fixed(c,16),certificate=certify(c,16),ann_checks=compare(c))
    return out

if __name__=='__main__':
    import sys
    if sys.argv[1]=='search':
        rows=[]
        with ProcessPoolExecutor(max_workers=4) as pool:
            for r in pool.map(search,seeds(),chunksize=1):
                rows.append(r);print(r['name'],r['stats'],r['hist'][:6],flush=True);write('g132_expand.json',dict(rows=rows))
    else:
        allrows=[x for r in read('g132_expand.json')['rows'] for x in r['rows']];allrows.sort(key=lambda r:(r['result']['gain'],-r['result']['covered_ann']));groups=[]
        for M in (6,8):
            rs=[r for r in allrows if r['spec']['order'].count('M')==M];groups+=select(rs)[:6]
        rng=random.Random(132002);jobs=[]
        for r in groups:
            o=r['spec']['order'];orders=[o];v=o.copy();rng.shuffle(v);orders.append(v)
            for order in orders:jobs.append((r,order,not r['result']['cycles']))
        print('groups',len(groups),'jobs',len(jobs),[(r['spec']['order'].count('M'),r['result']['gain'],r['result']['covered_ann']) for r in groups],flush=True)
        rows=[]
        with ProcessPoolExecutor(max_workers=4) as pool:
            for r in pool.map(realize,jobs,chunksize=1):
                rows.append(r);print(r['source'],r['timing_status'],r.get('native_status'),r.get('connected'),flush=True);write('g132_realize.json',dict(groups=groups,rows=rows))
