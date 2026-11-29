"""Refine ambiguous audits by explicit native paths; never equate overflow to proof."""
import random,glob
from collections import Counter
from g097_synthesis import *
from g096_pumping import embedding

def pending():
    rows=[];seen=set()
    for f in sorted(glob.glob(str(ROOT/'g097_tree_*.json'))+[str(ROOT/'g097_mutation.json')]):
        for r in load(Path(f).name)['rows']:
            if r['status'] not in ('overflow','node_bound'):continue
            k=canon(Universe.from_state(r['initial']))
            if k not in seen:seen.add(k);rows.append(r)
    return rows

def walk(initial,mode,seed=0,bound=64,steps=96):
    u=Universe.from_state(initial);u.capacity=bound+2;u.fuel=1000000;ps=[];rng=random.Random(seed);seen=set()
    for i in range(steps+1):
        pairs=u.active_pairs();cy=directed_cycle(u);pp=find_pump(u) if not cy else None
        out=dict(mode=mode,prefix=ps,terminal=u.state())
        if cy:return dict(status='directed_growth',cycle=cy,**out)
        if pp:return dict(status='embedded_growth',pump_index=pp[0],mapping=pp[1],**out)
        if not pairs:return dict(status='quiescent',**out)
        if len(u.agents)>bound:return dict(status='overflow',**out)
        if i==steps:return dict(status='step_bound',**out)
        k=canon(u)
        if k in seen:return dict(status='selected_cycle',**out)
        seen.add(k)
        if mode=='random':p=rng.choice(pairs)
        else:p=min(pairs,key=lambda p:(({u.agents[x] for x in p}=={'gamma','delta'})==(mode=='cleanup'),p))
        u.rewrite(*p);ps.append(p)

def run():
    rows=[];counts=Counter();attempts=Counter()
    for i,r in enumerate(pending()):
        ws=[]
        for j,mode in enumerate(('cleanup','mixed','random','random')):
            w=walk(r['initial'],mode,9700+i*4+j);ws.append(w);attempts[w['status']]+=1
            if w['status'] in ('directed_growth','embedded_growth','quiescent'):break
        s=w['status'] if w['status'] in ('directed_growth','embedded_growth','quiescent') else 'unresolved'
        counts[s]+=1;rows.append(dict(initial=r['initial'],meta=r['meta'],status=s,walks=ws))
    return dict(counts=dict(counts),attempts=dict(attempts),rows=rows)
if __name__=='__main__':save('g097_refinement.json',run())
