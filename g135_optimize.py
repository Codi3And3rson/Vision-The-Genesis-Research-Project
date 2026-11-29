"""Screen phase orders by exact strand-lag bounds before native realization."""
import json,random
from concurrent.futures import ProcessPoolExecutor
from g130_timing import solve_lags,reorder
from g130_endpoints import endpoint_graph
from g135_certify import edges,extremum,instantiate
from g134_realize import attempt

def screen(arg):
    source,o,i=arg;q=solve_lags(reorder(source,o));r=dict(index=i,order=o,status=q['status'])
    if 'spec' not in q:return r
    s=q['spec'];e=edges(s);w=[2 if k=='M' else -2 for k in o];N=sum(endpoint_graph(s)[3].values());hi=extremum(e,w);lo=extremum(e,[-x for x in w]);r.update(spec=s,initial=N,maximum=N+hi['extra'],minimum=N-lo['extra'],max_certificate=hi,min_certificate=lo);return r

def run():
    rs=json.load(open('g134_realize.json'))['rows'];source=rs[0]['spec'];rng=random.Random(135004);orders=[];seen={tuple(r['order']) for r in rs}
    for i in range(64):
        while True:
            o=(rs[9]['order'] if i<32 else source['order']).copy()
            if i<32:
                for _ in range(1+i%4):a,b=rng.sample(range(16),2);o[a],o[b]=o[b],o[a]
            else:rng.shuffle(o)
            if tuple(o) not in seen:seen.add(tuple(o));orders.append(o);break
    with ProcessPoolExecutor(max_workers=4) as pool:rows=list(pool.map(screen,[(source,o,i) for i,o in enumerate(orders)]))
    valid=sorted((r for r in rows if 'maximum' in r),key=lambda r:(r['maximum'],r['minimum'],r['initial']));print('screen',len(valid),[(r['index'],r['initial'],r['minimum'],r['maximum']) for r in valid[:8]],flush=True)
    winners=[]
    for r in valid[:4]:
        a=attempt((source,r['order'],r['index']));assert a.get('native_status')=='sat';assert a['spec']==r['spec'];assert a['initial']+a['bound']['extra']==r['maximum'];u,seq=instantiate(a['witness'],r['min_certificate']['counts']);assert len(u.agents)==r['minimum'];v,seq2=instantiate(a['witness'],r['max_certificate']['counts']);assert len(v.agents)==r['maximum'];a.update(min_state=u.state(),min_sequence=seq,max_sequence=seq2,minimum=r['minimum'],maximum=r['maximum']);winners.append(a)
    return dict(rows=rows,winners=winners)
if __name__=='__main__':z=run();json.dump(z,open('g135_optimize.json','w'));print('winners',[(r['index'],r['minimum'],r['maximum']) for r in z['winners']],flush=True)
