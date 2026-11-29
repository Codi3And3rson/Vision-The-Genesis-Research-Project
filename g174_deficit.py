"""Exact minimum lower-demand deficit by conflict-directed best-first search."""
from g174_research import *
import heapq

def deficit(A,d,cap=300,query_cap=5000):
    keys=sorted(d);start=tuple(d[k] for k in keys);queue=[(0,start)];seen={start};checks=0;history=[]
    while queue:
        cost,v=heapq.heappop(queue)
        if checks>=cap:return dict(status='capped',lower=cost,checks=checks,history=history)
        cur={k:n for k,n in zip(keys,v) if n};z=A.check(cur,query_cap);checks+=1
        if z['status']=='capped':return dict(status='capped',lower=cost,checks=checks,history=history)
        if z['status']=='reachable':return dict(status='exact',deficit=cost,checks=checks,demands=list(d.items()),witness=z,history=history)
        c=minimal(A,cur,query_cap);core=demands(c['core']);history.append(dict(cost=cost,vector=v,core=c['core']['demands']))
        # Even a nonminimal but proved excluded core suffices for exhaustive branching.
        for k,n in core.items():
            i=keys.index(k);w=list(v);w[i]=n-1;w=tuple(w)
            if w not in seen:seen.add(w);heapq.heappush(queue,(sum(start)-sum(w),w))
    raise AssertionError('empty demand is feasible')

def run():
    rows=load('g174_cores.json')['rows'];states,_=phase_states();out=[]
    for label in sorted({r['label'] for r in rows}):
        pool=[r for r in rows if r['category']=='redesign' and r['label']==label and r['minimal']]
        for r in sorted(pool,key=lambda r:(-len(r['core']['demands']),r['prefix']))[:2]:
            P=clone(r['root']);T,_=product(P,clone(states[r['phase']]));C=Constraints(P,T,r['K']);A=Compatibility(C);d=demands(r['initial']);z=deficit(A,d,100,1500)
            if z['status']=='exact':replay(C,P,z['witness'])
            out.append(dict(label=label,prefix=r['prefix'],K=r['K'],result=z));print('deficit',label,r['prefix'],z['status'],z.get('deficit',z.get('lower')),z['checks'],flush=True)
    save('g174_deficit.json',dict(rows=out));return out
if __name__=='__main__':run()
