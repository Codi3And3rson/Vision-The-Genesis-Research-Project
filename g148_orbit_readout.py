"""Constant and varying closed-path signals across nontrivial recurrent orbits."""
import json,random
from collections import defaultdict
from g148_readout import *

def main():
    rng=random.Random(14882);data=json.load(open('g144_branches.json'));out=[]
    for c,r in zip(json.load(open('g136_cores.json'))['rows'],json.load(open('g147_cover.json'))['rows']):
        b,tr,m=setup(c['core']);ws=wires(b);found={};os=[o for o in orbits(r) if o[0] and len(o)>1]
        for i,((a,p),(z,q)) in enumerate(ws):
            if p or q or b.agents[a]!='delta' or b.agents[z]!='delta':continue
            path=path_for(b,i)
            if path is None:continue
            mask=(1<<i)^sum(1<<j for j,_,_ in path)
            for o in os:
                bits=tuple((x&mask).bit_count()%2 for x in o);key=tuple(sorted(set(bits)))
                if key not in found or len(o)<len(found[key][3]):found[key]=(i,path,mask,o,bits)
        for key,(i,path,mask,o,bits) in found.items():
            for x,bit in zip(o,bits):
                u,lab=lift(b,x);order,idx=order_for(b,u,lab,i,path);assert idx==bit
                z=run_trial(u,order,dict(id=c['id'],maximum=2*c['maximum']),data,None,rng.randrange(2**32),delay=16,steps=64);z.update(orbit=o,voltage=x,bit=bit,edge=i,mask=mask,path=path,signal_class=list(key));out.append(z)
        print(c['id'],len(out),flush=True)
    json.dump(dict(rows=out),open('g148_orbit_readout.json','w'),indent=2)
if __name__=='__main__':main()
