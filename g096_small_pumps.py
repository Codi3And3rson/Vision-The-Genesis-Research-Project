"""Resolve fixed-bound overflow cases using induced-subnet pumping certificates."""
import json
from collections import Counter
from genesis_kernel import Universe
from g064_recurrence import native_step
from g096_pumping import patch_search
from g096_experiment import save

def run(rows,maxsize,steps,prefix_bound,reset=False):
    out=[]
    for row in rows:
        u=Universe.from_state(row['initial'])
        if reset:u.capacity=128;u.fuel=1000
        start=u.state();prefix=[];w=patch_search(u,maxsize=maxsize,steps=steps)
        for _ in range(prefix_bound):
            if w['status']=='pump' or not u.active_pairs():break
            p=min(u.active_pairs(),key=lambda p:({u.agents[x] for x in p}!={'gamma','delta'},p));prefix.append(native_step(u,p));w=patch_search(u,maxsize=maxsize,steps=steps)
        out.append(dict(initial=start,prefix=prefix,**w))
    return dict(counts=dict(Counter(r['status'] for r in out)),rows=out)

def experiment():
    rows=[r for n in (2,3,4) for r in json.load(open(f'g096_search_{n}.json'))['rows'] if r['status']=='overflow']
    a=run(rows,5,12,2,True)
    b=run([r for r in a['rows'] if r['status']=='unresolved'],7,24,8)
    return a,b
if __name__=='__main__':
    a,b=experiment();save('g096_small_pumps.json',a);save('g096_small_refined.json',b)
