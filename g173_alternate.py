"""Select distinct native parent phases from alternative schedules."""
from g173_compat import *
import random

def run():
    roots=load('g168_repair.json')['rows'];states,_=phase_states();D=clone(states[31]);rng=random.Random(173);out=[]
    inherited={canon(clone(x['root'])) for x in load('g173_results.json')['redesign']}
    for row in roots:
        R=clone(row['root']);seen=set(inherited);found=0
        for attempt in range(50):
            u=clone(R);tr=[];length=rng.choice((5,8,11,14))
            for _ in range(length):
                pairs=u.active_pairs()
                if not pairs:break
                p=rng.choice(sorted(pairs));u.rewrite(*p);tr.append(p)
                if len(components(u))!=1:break
            if len(tr)!=length or len(components(u))!=1:continue
            c=canon(u)
            if c in seen:continue
            seen.add(c);T,_=product(u,D);z=screen(u,T,4,10,1500);z.update(label=row['label'],attempt=attempt,trace=tr,root=u.state());z['solve']=None if z['excluded_by_compatibility'] else solve(u,T,4,1500);out.append(z);found+=1;save('g173_alternate.json',dict(rows=out));print(row['label'],attempt,z['excluded_by_compatibility'],None if z['solve'] is None else z['solve']['stats'],flush=True)
            if found==3:break
    return dict(rows=out)
if __name__=='__main__':run()
