"""Recompute certificates and native positive witnesses; does not rewrite files."""
from g174_deficit import *
def norm(x):return json.loads(json.dumps(x))
def demo():
    rows=load('g174_cores.json')['rows'];states,_=phase_states();st=collections.Counter();ix={}
    for r in rows:
        P=clone(r['root']);T,_=product(P,clone(states[r['phase']]));C=Constraints(P,T,r['K']);A=Compatibility(C);d=demands(r['core']);assert A.check(d,5000)['status']=='excluded'
        for q in r['relax']:
            z=A.check(demands(q),5000);assert z['status']==q['status']
            if z['status']=='reachable':replay(C,P,z);st['relaxation_replays']+=1
        st['cores']+=1;st['minimal']+=r['minimal'];st['size_'+str(len(d))]+=1;st['units']+=sum(d.values());st['initial_units']+=sum(v for _,v in r['initial']['demands']);st['core_nodes']+=r['core']['stats']['nodes'];st['reduction_queries']+=len(r['history']);ix[r['label'],r['prefix']]=r if r['category']=='redesign' else ix.get((r['label'],r['prefix']))
    results={'cores':dict(st)};st=collections.Counter()
    for r in load('g174_relief.json')['rows']:
        b=ix[r['label'],r['prefix']];P=clone(b['root']);T,_=product(P,clone(states[b['phase']]));st['cores']+=1
        for t in r['tests']:
            C=Constraints(P,T,t['K']);z=Compatibility(C).check(demands(b['core']),5000);assert norm(z)==t['result'];st[z['status']]+=1
            if z['status']=='reachable':assert norm(replay(C,P,z))==t['witness'];st['relieved_cores']+=1
    results['relief']=dict(st);st=collections.Counter()
    D=clone(states[31])
    for r in load('g174_design.json')['rows']:
        for i,b in enumerate(r['candidates']):
            P=clone(r['base']);
            for p in b['trace']:P.rewrite(*p);assert len(components(P))==1
            assert P.state()==b['root'];T,_=product(P,D);C=Constraints(P,T,4);z=Compatibility(C).check(demands(b['core']),1500);assert norm(z)==b['core'];st['candidates']+=1;st['core_'+z['status']]+=1;st['zero_demand']+=not z['demands']
            if z['status']=='reachable':replay(C,P,z)
            if i in r['selected']:
                s=C.solve(P,T,4,10000);assert norm(s)==b['endpoint'];st['endpoint_'+('witness' if s['witness'] else 'negative' if s['complete'] else 'capped')]+=1;st['endpoint_nodes']+=s['stats']['nodes']
    results['design']=dict(st);st=collections.Counter()
    for r in load('g174_daughters.json')['rows']:
        D=clone(r['root']);u=clone(D);mn=mx=len(u.agents)
        for p in r['trace']:u.rewrite(*p);mn=min(mn,len(u.agents));mx=max(mx,len(u.agents));assert len(components(u))==1
        assert u.state()==r['final'] and [mn,mx]==r['observed_range'] and not set(D.agents)&set(u.agents);st['daughters']+=1;st['continuation_events']+=len(r['trace'])
        for b in r['tests']:
            P=clone(b['root']);T,_=product(P,D);s=solve(P,T,4,10000);assert norm(s)==b['result'];st['endpoint_'+('witness' if s['witness'] else 'negative' if s['complete'] else 'capped')]+=1;st['endpoint_nodes']+=s['stats']['nodes']
    results['daughters']=dict(st);st=collections.Counter()
    for r in load('g174_deficit.json')['rows']:
        b=ix[r['label'],r['prefix']];P=clone(b['root']);T,_=product(P,clone(states[b['phase']]));C=Constraints(P,T,r['K']);z=deficit(Compatibility(C),demands(b['initial']),100,1500);assert norm(z)==r['result'];st[z['status']]+=1;st['checks']+=z['checks']
        if z['status']=='exact':replay(C,P,z['witness']);st['deficit_'+str(z['deficit'])]+=1
    results['deficit']=dict(st);return results
if __name__=='__main__':print(json.dumps(demo(),indent=2))
