"""Optional independent binary-optimization audit (requires NumPy/SciPy).
The primary G-198 exclusion is standard-library exhaustive cone-union search.
"""
from g198_union import *
import numpy as np
import scipy
from scipy.optimize import milp, LinearConstraint, Bounds
from scipy.sparse import lil_matrix

def minimize(f,pr):
    q=f['quota'];rm=[int(x,16) for x in f['rule_masks']];deps=[int(x,16) for x in f['deps']];av=int(pr['available_mask'],16);must=int(pr['mandatory_mask'],16)
    mixed=[i for i in range(len(deps)) if av&rm[0]&(1<<i)];anns=[i for i in range(len(deps)) if av&(rm[1]|rm[2])&(1<<i)];ids=mixed+anns;ix={i:j for j,i in enumerate(ids)};n=len(ids);constraints=[];lower=[];upper=[]
    for k in (1,2):
        constraints.append({ix[i]:1 for i in anns if rm[k]&(1<<i)});lower.append(q[k]);upper.append(q[k])
    for i in anns:
        for j in mixed:
            if deps[i]&(1<<j):constraints.append({ix[i]:1,ix[j]:-1});lower.append(-np.inf);upper.append(0)
    c=np.array([1. if i in mixed else 0. for i in ids]);lb=np.array([1. if must&(1<<i) else 0. for i in ids]);a=lil_matrix((len(constraints),n))
    for j,row in enumerate(constraints):
        for k,v in row.items():a[j,k]=v
    r=milp(c,integrality=np.ones(n),bounds=Bounds(lb,np.ones(n)),constraints=LinearConstraint(a.tocsr(),lower,upper),options={'time_limit':15,'mip_rel_gap':0})
    assert r.status in (0,2),r.message
    optimum=None if r.status==2 else round(r.fun)
    if optimum is not None:
        x=np.rint(r.x).astype(int);assert all(v in (0,1) for v in x);y=a.tocsr()@x;assert np.all(y>=np.array(lower)-1e-8) and np.all(y<=np.array(upper)+1e-8);assert int(c@x)==optimum
    return dict(minimum_mixed=optimum,required_mixed=q[0],infeasible=optimum is None or optimum>q[0],variables=n,constraints=len(constraints),solver_status=int(r.status))

def run():
    out=[]
    for name in ('g198_recovery.json','g198_deep.json'):
        for r in read(name)['rows']:
            for y in r['rows']:
                if y['status']!='capped':continue
                f=y['frontier'];pr=y['propagation'];u=union_test(f,pr);assert u['status']=='quota_impossible';z=minimize(f,pr);assert z['infeasible'];out.append(dict(profile=r['profile'],quota=f['quota'],union=u,independent=z));print(r['profile'],f['quota'],z,flush=True)
    open('g198_milp_audit.json','w').write(json.dumps(dict(scipy=scipy.__version__,rows=out),separators=(',',':'))+'\n')
if __name__=='__main__':run()
