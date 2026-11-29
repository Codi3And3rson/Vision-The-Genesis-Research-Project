"""Construct explicit integer mixed-slot lag witnesses for exhaustive phase-cover survivors."""
import numpy as np,itertools,json,sys
from collections import Counter
from pathlib import Path

def experiment(path):
    p=np.array([list(map(int,s.split())) for s in Path(path).read_text().splitlines()],dtype=np.int64);stats=Counter();examples={};hist=Counter();g=p[:,:4];d=p[:,4:8];en=p[:,8:10];ix=np.arange(len(p));gp=np.take_along_axis(g,d//2,axis=1);dp=np.take_along_axis(d,g//2,axis=1);good=(gp//2==dp//2)&(g%2==gp%2)&(d%2==dp%2);entry=np.zeros_like(g,dtype=bool);entry[ix[:,None],en]=True;assert np.all(good|entry)
    # Lag variables are arbitrary positive integers: baseline 1 is legal for every phase order.
    # For a structural handshake match, zero timing mismatch is required iff not an entry.
    z=np.zeros((len(p),4,8),dtype=np.int64)
    for j in range(4):
        z[:,j,j]+=1;z[ix,j,4+g[:,j]//2]+=1;z[:,j,4+j]-=1;z[ix,j,d[:,j]//2]-=1
    found=np.zeros(len(p),dtype=bool);lags=np.zeros((len(p),8),dtype=np.int64)
    for vals in itertools.product((1,2),repeat=8):
        ids=np.flatnonzero(~found)
        if not len(ids):break
        h=z[ids]@np.array(vals,dtype=np.int64);ok=np.all((~good[ids])|((h!=0)==entry[ids]),axis=1);sel=ids[ok];found[sel]=True;lags[sel]=vals
    for k in range(len(p)):
        key=int(good[k].sum());stats['phase_port_matches_'+str(key)]+=1;stats['integer_witnesses']+=bool(found[k]);hist[key,int(lags[k].max())]+=1
        if found[k] and str(key) not in examples:examples[str(key)]=dict(g=g[k].tolist(),d=d[k].tolist(),entry=en[k].tolist(),lags=lags[k].tolist(),timing=(z[k]@lags[k]).tolist())
    assert found.all(),int((~found).sum())
    return dict(stats=dict(stats),hist=[[*k,v] for k,v in sorted(hist.items())],examples=examples)
if __name__=='__main__':
    r=experiment(sys.argv[1]);print(r);json.dump(r,open('g127_integer.json','w'),indent=2)
