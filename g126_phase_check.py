"""Independent exhaustive phase-port and exact integer timing certificate audit.
Only NumPy used to enumerate injection pairs; no SMT or native wire equations.
"""
import itertools,json, numpy as np
from collections import Counter

def check(m):
    p=np.array(list(itertools.permutations(range(2*m),m)),dtype=np.int16);n=len(p);idx=np.arange(m);hist=Counter();reachhist=Counter();by=Counter();timing=Counter();coeffhist=Counter();examples=[]
    # For every fixed gamma injection, broadcast over all delta injections.
    coefs=list(itertools.product((-1,0,1),repeat=m-1))
    for g in p:
        d=p;a=g//2;b=d//2;gp=g[b];dp=d[:,a]
        good=(gp//2==dp//2)&(g%2==gp%2)&(d%2==dp%2);matches=good.sum(axis=1)
        hist.update(dict(zip(*np.unique(matches,return_counts=True))))
        for t in range(m):
            cand=np.flatnonzero((matches>=m-1)&((matches==m)|(~good[:,t])))
            if not len(cand):continue
            ds=d[cand];origin=gp[cand]//2;dm=matches[cand];reach=np.zeros((len(cand),m),dtype=bool);reach[:,t]=True
            for _ in range(m):
                nxt=reach[:,a] | np.take_along_axis(reach,ds//2,axis=1) | np.take_along_axis(reach,origin,axis=1);nxt[:,t]=False;reach|=nxt
            counts=reach.sum(axis=1);reachhist.update(dict(zip(*np.unique(counts,return_counts=True))))
            by.update((int(x),int(y)) for x,y in zip(dm,counts))
            for delta,match in zip(ds[counts==m],dm[counts==m]):
                assert match==m,(g,delta,t)
                # Construct timing equation coefficient rows over 2m consumption-slot lags.
                rows=np.zeros((m,2*m),dtype=np.int16)
                for j in range(m):
                    rows[j,j]+=1;rows[j,m+g[j]//2]+=1;rows[j,m+j]-=1;rows[j,delta[j]//2]-=1
                others=rows[[j for j in range(m) if j!=t]];found=None
                # Explicit exact small-integer identity certificate, not rank or floating point.
                for c in coefs:
                    if np.array_equal(np.array(c,dtype=np.int16)@others,rows[t]):found=c;break
                if found is None:timing['uncertified']+=1;examples.append(dict(g=list(map(int,g)),d=list(map(int,delta)),target=t,rows=rows.tolist()))
                else:timing['identity']+=1;coeffhist[found]+=1
    return dict(creations=m,injections=n,pairs=n*n,phase_port_matches={str(int(k)):int(v) for k,v in sorted(hist.items())},reachable={str(int(k)):int(v) for k,v in sorted(reachhist.items())},by_matches=[[int(a),int(b),int(v)] for (a,b),v in sorted(by.items())],timing=dict(timing),coefficients=[[list(k),v] for k,v in sorted(coeffhist.items())],uncertified_examples=examples)
if __name__=='__main__':
    out=[check(m) for m in (2,4)];print(json.dumps(out,indent=2));json.dump(out,open('g126_phase_check.json','w'),indent=2)
