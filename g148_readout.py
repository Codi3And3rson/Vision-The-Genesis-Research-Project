"""Present path-anchored holonomy readout; native relay executes the selected matching."""
import json,random
from collections import Counter,defaultdict
from g147_cover import setup,wires,lift,gauge,sweep,xor_map,clone
from g147_recur import orbits
from g144_conditional import run_trial,matching,MATCHES

def path_for(b,i):
    ws=wires(b);(a,_),(z,_)=ws[i];adj=defaultdict(list)
    for j,((v,p),(w,q)) in enumerate(ws):
        if j!=i:adj[v].append((w,j,(v,p),(w,q)));adj[w].append((v,j,(w,q),(v,p)))
    paths={a:[]};todo=[a]
    for v in todo:
        for w,j,p,q in adj[v]:
            if w not in paths:paths[w]=paths[v]+[(j,p,q)];todo.append(w)
    return paths.get(z)

def order_for(b,u,lab,i,path):
    (a,_),(z,_)=wires(b)[i];aa=[lab[a,s] for s in range(2)];bb=[]
    for x in aa:
        for j,p,q in path:
            x,k=u.wires[x,p[1]];assert k==q[1]
        bb.append(x)
    assert set(bb)=={lab[z,s] for s in range(2)}
    order=aa+bb;return order,MATCHES.index(matching(u,order))

def main():
    rng=random.Random(14881);data=json.load(open('g144_branches.json'));res=[];surveys=[]
    for c,r in zip(json.load(open('g136_cores.json'))['rows'],json.load(open('g147_cover.json'))['rows']):
        b,tr,m=setup(c['core']);ws=wires(b);os=[o for o in orbits(r) if o[0]];cases=[]
        for i,((a,p),(z,q)) in enumerate(ws):
            if p or q or b.agents[a]!='delta' or b.agents[z]!='delta':continue
            path=path_for(b,i)
            if path is None:continue
            mask=(1<<i)^sum(1<<j for j,_,_ in path);classes=defaultdict(list)
            for o in os:classes[tuple(sorted({(x&mask).bit_count()%2 for x in o}))].append(o)
            surveys.append(dict(id=c['id'],edge=i,path=path,classes={str(k):len(v) for k,v in classes.items()}))
            if (0,) not in classes or (1,) not in classes:continue
            for bit in (0,1):
                # Prefer shortest fixed relative orbit, then lowest encoding. No future native partner lookup.
                o=min(classes[(bit,)],key=lambda o:(len(o),o[0]));cases.append((i,path,mask,bit,o))
        for i,path,mask,bit,o in cases:
            for x in o:
                u,lab=lift(b,x);order,idx=order_for(b,u,lab,i,path);assert idx==bit
                # Arbitrary local sheet relabels leave path-relative readout invariant.
                for _ in range(8):
                    g={a:rng.randrange(2) for a in b.agents};y=x
                    for j,((a,p),(z,q)) in enumerate(ws):y^=(g[a]^g[z])<<j
                    v,ll=lift(b,y);oo,ii=order_for(b,v,ll,i,path);assert ii==bit
                core=dict(id=c['id'],maximum=2*c['maximum']);trial=run_trial(u,order,core,data,None,rng.randrange(2**32),delay=24,steps=96)
                assert trial['branch']==bit;trial.update(voltage=x,orbit=o,edge=i,path=path,mask=mask,bit=bit,gauge_checks=8);res.append(trial)
        print(c['id'],len(res),flush=True)
        json.dump(dict(survey=surveys,rows=res),open('g148_readout.json','w'),indent=2)
if __name__=='__main__':main()
