"""New species-balanced boundary seeds with four required active roots."""
from g115_period import *
from g115_species import Species

def seeds(n,attempts):
    rng=random.Random(115900+n);seen=set()
    for _ in range(attempts):
        u=Universe(capacity=8192,fuel=1000000)
        for t in ('gamma','delta','gamma','delta','gamma','gamma','delta','delta')+tuple(rng.choice(('gamma','delta')) for i in range(n-8)):u.new_agent(t)
        for a in (1,3,5,7):u.connect((a,0),(a+1,0))
        slots=[(a,i) for a in range(1,9) for i in (1,2)]
        for a in range(9,n+1):
            p=rng.choice(slots);slots.remove(p);u.connect(p,(a,0));slots.extend(((a,1),(a,2)))
        rng.shuffle(slots)
        while slots:u.connect(slots.pop(),slots.pop())
        assert not passive(u)[0] and free(u)==0
        k=canon(u)
        if k not in seen:seen.add(k);yield u

def experiment():
    c=Counter();rows=[];examples=[]
    for n in (8,12,16):
        selected=0
        for u in seeds(n,80):
            c['generated']+=1;s=Species(u);P=s.solve();count=P.get((2,1,1),0)
            if not count:continue
            c['qualified']+=1;c['balanced_options']+=count
            b=s.unrank((2,1,1),0);w,births=predict(u,b);native(u,b,w,births);c['native_steps']+=4
            assert not passive(w)[0] and Counter(w.agents.values())==Counter(u.agents.values());c['owner_matches']+=signature(w)==signature(u)
            m=correspondence(w,u);c['direct_return']+=m is not None
            if m is not None:
                # Do not silently treat a positive result as a negative; capture candidate.
                c['candidate']+=1;examples.append(dict(initial=u.state(),batch=b,terminal=w.state(),mapping=m))
            if selected>=8:continue
            selected+=1;r=closure(u,8,128);c['closures']+=1;c[r['status']]+=1;c['nodes']+=r['nodes'];c['expanded']+=r['stats']['expanded'];c['maps']+=r['stats']['maps'];c['longest']=max(c['longest'],r.get('longest',0))
            p=path(u,steps=128,bound=128);v=clone(u);total=0
            for pair,wt,rule in p['trace']:
                assert v.rewrite(*pair)==rule;total+=wt;z,f,_=core_forest(v);assert len(f)==total;c['classification_replay']+=1
            z,f,_=core_forest(v);assert canon(z)==canon(clone(p['terminal']));c['classification_'+p['status']]+=1
            if p['status']=='terminal':assert not v.active_pairs()
            if p['status']=='flow_growth':
                cy=mixed_cycle(v);assert cy;pop=len(v.agents)
                for _ in range(8):cy,pair=cycle_step(v,cy);c['growth_steps']+=1
                assert len(v.agents)==pop+16
            rows.append(dict(initial=u.state(),batch=b,terminal=w.state(),closure=r,classification=p))
    return dict(stats=dict(c),rows=rows,examples=examples)
if __name__=='__main__':
    r=experiment();write('g115_seed.json',r);print(r['stats'],flush=True)
