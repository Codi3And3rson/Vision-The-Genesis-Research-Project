"""Native realization of closed long-path endpoint shapes."""
from g131_realize import select
from g130_timing import solve_lags,reorder
from g130_endpoints import *
from g131_shapes import shape
from g129_synthesis import splice_classes
from concurrent.futures import ProcessPoolExecutor

def attempt(args):
    i,source,o=args;s=reorder(source,o);r=solve_lags(s,wind=False);r.update(group=i,order=o)
    if 'spec' not in r:return r
    q=r['spec'];st,ev,m=build(q);base,names=encode(st,ev,m,False,closed=True);base+='\n'+budget(st,ev,2)
    status,model=Solver().run(base,names,timeout=5000);r['native_status']=status
    if status=='sat':
        u,tr,c=materialize(st,ev,m,model);l=period(c);a=analyse_defects(c);assert l['closed'] and l['R']==2 and l['X']==1 and l['Q']==0;assert a['stats']['entries']==2;z=shape(q);assert a['gain']==z['gain'] and len(a['covered'])==z['covered_ann'];assert not any(c['shedding']);assert connected(u)
        r.update(witness=c,lineage=a,ledger=l,replay=repeat_fixed(c,64),certificate=certify(c,32))
    return r

def experiment():
    groups=select([r for r in read('g131_shapes.json')['rows'] if r['result']['covered_ann']==6 and not r['result']['cycles']]);rng=random.Random(131002);tasks=[];stats=Counter();rows=[];tops=set()
    for i,r in enumerate(groups):
        s=r['spec'];orders=[s['order']];seen={tuple(s['order'])}
        while len(orders)<8:
            o=s['order'].copy();rng.shuffle(o)
            if tuple(o) not in seen:orders.append(o);seen.add(tuple(o))
        tasks.extend((i,s,o) for o in orders)
    print('closed groups',len(groups),flush=True)
    with ProcessPoolExecutor(max_workers=4) as pool:
        for r in pool.map(attempt,tasks,chunksize=1):
            stats['queries']+=1;stats['timing_'+str(r['status'])]+=1
            if 'native_status' in r:stats['native_'+r['native_status']]+=1
            if 'witness' in r:
                stats['witnesses']+=1;tops.add(repr(canon(clone(r['witness']['initial']))));stats['full_ancestry']+=len(r['lineage']['covered'])==6;stats['connected']+=1;stats['gain_'+str(r['lineage']['gain'])]+=1;stats['periods']+=r['replay']['periods']+r['certificate']['replay']['periods'];stats['rewrites']+=r['replay']['rewrites']+r['certificate']['replay']['rewrites']
            rows.append(r);print(dict(stats),flush=True)
            write('g131_closed.json',dict(stats=dict(stats),groups=groups,rows=rows))
    stats['distinct_topologies']=len(tops);return dict(stats=dict(stats),groups=groups,rows=rows)
if __name__=='__main__':
    z=experiment();write('g131_closed.json',z);print(z['stats'],flush=True)
