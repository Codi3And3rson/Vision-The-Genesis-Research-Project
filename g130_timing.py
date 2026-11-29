"""Exact affine endpoint timing equations with integer feasibility search.
SciPy MILP supplies candidates; all accepted integer vectors are rechecked
by the independent endpoint observer and original native SMT equations.
"""
from g130_endpoints import *
from g129_synthesis import splice_classes
from scipy.optimize import milp, LinearConstraint, Bounds
import numpy as np

def timing_vector(a,spec,wind=False):
    T=len(spec['order']);out=[];lo=[];hi=[]
    for p in a['principal_paths']:
        assert p['phase_match'];t,k=p['start_event'];j,h=p['end_event'];target=t+T*k
        out.append(T*(h-k));lo.append(0);hi.append(0)
        for j,h in p['splices']:
            out.append(target-(j+T*h));lo.append(1);hi.append(np.inf)
        for v,h in p['path']:
            born=[i for i,c in enumerate(spec['order']) if c=='M'][v[1]//2]
            out.append(target-(born+T*h));lo.append(1);hi.append(np.inf)
    if wind:
        for c in a['closed_components']:
            out.append(c['winding']);lo.append(1);hi.append(np.inf)
    return np.array(out,dtype=np.int64),np.array(lo),np.array(hi)

def solve_lags(spec,wind=False,signflip=False):
    s=deepcopy(spec);s['delays']=[];a=audit(s);assert a['stats']['phase_mismatch']==0
    base,lo,hi=timing_vector(a,s,wind);slots=[(sp,i) for sp in ('g','d') for i in range(s['order'].count('M')*2)];cols=[]
    for sp,i in slots:
        q=deepcopy(s);q['delays']=[[sp,i,1]];v,_,_=timing_vector(audit(q),q,wind);cols.append(v-base)
    A=np.array(cols).T
    if wind and signflip:
        n=len(a['closed_components']);lo[-n:]=-np.inf;hi[-n:]=-1
    fit=milp(np.ones(len(slots)),integrality=np.ones(len(slots)),bounds=Bounds(0,np.inf),constraints=LinearConstraint(A,lo-base,hi-base),options={'time_limit':2})
    result=dict(status=int(fit.status),message=fit.message,variables=len(slots),constraints=len(base))
    if fit.x is not None:
        x=np.rint(fit.x).astype(int);v=base+A@x;assert all(v>=lo) and all(v<=hi) and min(x)>=0;s['delays']=[[*p,int(k)] for p,k in zip(slots,x) if k];z=audit(s);assert z['valid'];result.update(spec=s,audit=z,extra=int(sum(x)))
    return result

def reorder(spec,order):
    q=deepcopy(spec);q['order']=order;q['delays']=[];M=spec['order'].count('M');# original per-species order grouped M then same-species A
    for sp in ('g','d'):
        a=spec[sp];mi=0;ai=M;z=[]
        for k in order:
            if k=='M':z.append(a[mi]);mi+=1
            elif k==sp.upper():z.extend(a[ai:ai+2]);ai+=2
        q[sp]=z
    return q

def run_order(args):
    source,o=args;s=reorder(source,o);r=solve_lags(s,wind=True)
    if 'spec' not in r:r=solve_lags(s,wind=True,signflip=True)
    r['order']=o
    if 'spec' in r:
        q=r['spec'];st,ev,m=build(q);base,names=encode(st,ev,m,False);base+='\n'+budget(st,ev,2)+'\n'+splice_classes(st,ev,'open');status,model=Solver().run(base,names,timeout=4000);r['native_status']=status
        if status=='sat':
            u,tr,c=materialize(st,ev,m,model);a=analyse_defects(c);assert a['stats']['entries']==2;assert period(c)['Q']==2;assert not any(c['shedding']);r.update(witness=c,lineage=a,replay=repeat_fixed(c,64),certificate=certify(c,32))
    return r

def experiment():
    source=read('g130_universal.json')['spec'];rng=random.Random(130004);orders=[source['order']];seen={tuple(orders[0])}
    while len(orders)<16:
        o=source['order'].copy();rng.shuffle(o)
        if tuple(o) not in seen:orders.append(o);seen.add(tuple(o))
    rows=[];stats=Counter()
    with ProcessPoolExecutor(max_workers=4) as pool:
        for r in pool.map(run_order,[(source,o) for o in orders]):
            stats['timing_'+str(r['status'])]+=1
            if 'native_status' in r:stats['native_'+r['native_status']]+=1
            if 'witness' in r:stats['witnesses']+=1
            rows.append(r);print(len(rows),dict(stats),flush=True);write('g130_timing.json',dict(stats=dict(stats),rows=rows))
    return dict(stats=dict(stats),rows=rows)
if __name__=='__main__':
    z=experiment();write('g130_timing.json',z);print(z['stats'],flush=True)
