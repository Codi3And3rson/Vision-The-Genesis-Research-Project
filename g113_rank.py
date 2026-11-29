"""Exact integer boundary-matrix invariants and finite-data rank search."""
from g113_algebra import *
from g109_boundary import boundary_matrix
from fractions import Fraction
import numpy as np
from scipy.optimize import linprog

def vector(u):
    f=features(u);o=owners(u);sz=Counter(o.values());f['owner_sq']=sum(x*x for x in sz.values());f['owner_cube']=sum(x**3 for x in sz.values());f['cross_owner']=sum(o[a[0]]!=o[b[0]] for a,b in u.wires.items() if a<b);ts=core_forest(u)[2];f['partner_product']=sum(ts[a]*ts[b] for a,b in u.active_pairs())
    B=boundary_matrix(u)
    if B is None:return None
    M,S,T=B;rows=[[M[s,t] for t in T] for s in S];cols=list(zip(*rows)) if rows else []
    f['path_sum']=sum(map(sum,rows));f['path_sq']=sum(x*x for row in rows for x in row);f['path_cube']=sum(x**3 for row in rows for x in row);f['row_sq']=sum(sum(row)**2 for row in rows);f['col_sq']=sum(sum(col)**2 for col in cols);f['support']=sum(x>0 for row in rows for x in row)
    # Sum of squared 2x2 minors via Gram determinant identity, invariant to row/column permutations.
    f['minor_sq']=sum(sum(x*x for x in a)*sum(y*y for y in b)-sum(x*y for x,y in zip(a,b))**2 for a,b in combinations(rows,2))
    return f

def experiment():
    from g111_validate import records
    from g112_macro import admissible,free
    vs={};c=Counter();roots=[r for _,_,r in records()]+read('g112_target.json')['rows']
    for r in roots:
        u=clone(r['initial']);
        if not admissible(u):continue
        a=vector(u)
        if a is None:continue
        c['roots']+=1
        for p in u.active_pairs():
            v,w,_=observe(u,p)
            if w or not admissible(v) or free(u)!=free(v):continue
            b=vector(v)
            if b is None:continue
            c['edges']+=1;d={k:b[k]-a[k] for k in a.keys()|b.keys() if b[k]!=a[k]};vs.setdefault(tuple(sorted(d.items())),dict(initial=u.state(),pair=p,terminal=v.state(),changes=d))
    rs=list(vs.values());keys=sorted({k for r in rs for k in r['changes']});X=np.array([[r['changes'].get(k,0) for k in keys] for r in rs],dtype=int)
    out=dict(stats=dict(c),vectors=len(rs),features=keys)
    res=linprog(np.zeros(len(rs)),A_eq=np.vstack([X.T,np.ones(len(rs))]),b_eq=np.r_[np.zeros(len(keys)),1],bounds=(0,None),method='highs')
    if res.success:
        ids=[i for i,x in enumerate(res.x) if x>1e-9];weights=[Fraction(float(res.x[i])).limit_denominator(100000000) for i in ids]
        if sum(weights)!=1 or not all(sum(w*int(X[i,j]) for i,w in zip(ids,weights))==0 for j in range(len(keys))):
            import sympy as sp
            A=sp.Matrix([[int(X[i,j]) for i in ids] for j in range(len(keys))]+[[1]*len(ids)]);sol=A.gauss_jordan_solve(sp.Matrix([0]*len(keys)+[1]))[0];weights=[Fraction(str(w)) for w in sol]
        assert all(w>0 for w in weights) and sum(weights)==1 and all(sum(w*int(X[i,j]) for i,w in zip(ids,weights))==0 for j in range(len(keys)))
        out.update(status='exact_obstruction',witnesses=[dict(weight=str(w),**rs[i]) for i,w in zip(ids,weights)])
    else:
        fit=linprog(np.zeros(len(keys)),A_ub=X,b_ub=-np.ones(len(rs)),bounds=[(None,None)]*len(keys),method='highs')
        if fit.success:
            w=[Fraction(float(x)).limit_denominator(1000000) for x in fit.x];assert all(sum(q*int(x) for q,x in zip(w,row))<0 for row in X);out.update(status='finite_data_rank',weights={k:str(x) for k,x in zip(keys,w)})
        else:out.update(status='no_exact_certificate')
    return out
if __name__=='__main__':
    r=experiment();write('g113_rank.json',r);print({k:v for k,v in r.items() if k!='witnesses'},len(r.get('witnesses',[])),flush=True)
