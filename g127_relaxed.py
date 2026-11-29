"""Remove connectedness constraint to independently test whether it caused exclusions."""
from g127_search import *
def query_relaxed(r):
    st,ev,m=build(r['spec']);s,names=encode(st,ev,m,False);status,model=Solver().run(s+'\n'+saturation(st,ev),names,timeout=2000);out=dict(spec=r['spec'],status=status,cover=r['cover'])
    if status=='sat':
        u,tr,c=materialize(st,ev,m,model);h,a,z=verify(c);assert len(h['requires_return'])==2 and a['directed_ann_outputs']==2;out.update(witness=c,routes=a,connected=connected(u),replay=repeat_fixed(c,64))
    return out

def experiment():
    rs=[r for f in ('g127_search.json','g127_remaining.json') for r in read(f)['rows'] if not r['cover']['uncovered']];rows=[];stats=Counter()
    with ProcessPoolExecutor(max_workers=4) as pool:
        for r in pool.map(query_relaxed,rs,chunksize=2):
            rows.append(r);stats[r['status']]+=1
            if len(rows)%100==0:print(len(rows),dict(stats),flush=True)
    return dict(stats=dict(stats),rows=rows)
if __name__=='__main__':
    r=experiment();write('g127_relaxed.json',r);print(r['stats'],flush=True)
