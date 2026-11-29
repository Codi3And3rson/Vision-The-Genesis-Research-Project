from g167_research import *

def run():
    base=load('g167_screen.json');rows=[]
    # All repeated-split candidates, not just the most favorable one.
    for b in base['rows']:
        if len(b['splits'])<2:continue
        z=scan(clone(b['root']),120,1280,6000,80);z['label']=b['label'];rows.append(z)
        print(z['label'],z['stop'],len(z['hist'])-1,len(z['events']),len(z['splits']),len(z['extinct']),z['hist'][-1],z['active_bound'],z['component_bound'],flush=True)
    # Seeded local perturbations of the repeated-split candidates.
    rng=random.Random(167002);seen={canon(clone(b['root'])) for b in base['rows']};mut=[];skip=collections.Counter()
    for b in rows:
        for i in range(12):
            v=mutate(rng,clone(b['root']))
            if len(parts(v,v.agents))!=1 or not v.active_pairs():skip['ineligible']+=1;continue
            k=canon(v)
            if k in seen:skip['duplicate']+=1;continue
            seen.add(k);z=scan(v,30,384,1200,64);z['label']=b['label']+':'+str(i);mut.append(z)
    save('g167_extended.json',dict(rows=rows,mutations=mut,skips=dict(skip)))
    print('mutations',len(mut),sum(len(z['events']) for z in mut),sum(len(z['splits']) for z in mut),sum(len(z['matches']) for z in mut),flush=True)
if __name__=='__main__':run()
