from g167_research import *

def run():
    z=load('g167_screen.json');ex=load('g167_extended.json');rng=random.Random(167003);controls=[];branches=[]
    D=clone(phase_states()[0][31]);known={canon(clone(s)) for s in phase_states()[0]}
    # Include round-cycle configurations certified by the inherited recurrence.
    for r in load('g166_waves.json')['rows']:
        if r['label'].startswith('phase_'):known.add(canon(clone(r['final'])))
    for r in z['controls']:
        u=clone(r['root']);u.capacity=10000;u.fuel=1000000
        for p in r['control']['trace']:u.rewrite(*p)
        assert u.state()==r['control']['final'];ds=[]
        for s in parts(u,u.agents):
            v=sub(u,s);assert mapping(D,v);t=[];mn=mx=len(v.agents)
            for _ in range(128):
                p=rng.choice(v.active_pairs());v.rewrite(*p);t.append(p);mn=min(mn,len(v.agents));mx=max(mx,len(v.agents));assert 12<=len(v.agents)<=52
            assert not s&set(v.agents);ds.append(dict(ids=sorted(s),trace=t,final=v.state(),range=[mn,mx]))
        controls.append(dict(n=r['control']['daughter_count'],daughters=ds))
    for r in ex['rows']:
        u=clone(r['final']);ds=[]
        for s in parts(u,u.agents):
            v=sub(u,s);c=canon(v) in known if len(s)<=52 else False
            x=scan(v,40,max(640,len(s)),1500,64);x['certified_phase_match']=c;ds.append(x)
        branches.append(dict(label=r['label'],branches=ds))
        print(r['label'],[(len(x['root']['agents']),x['certified_phase_match'],x['stop'],len(x['splits']),len(x['extinct']),len(x['events'])) for x in ds],flush=True)
    save('g167_lineages.json',dict(controls=controls,branches=branches))
if __name__=='__main__':run()
