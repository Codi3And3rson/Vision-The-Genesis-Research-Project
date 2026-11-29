from g173_compat import *
def run():
    states,_=phase_states();known=certified();roots=load('g168_repair.json')['rows'];out=dict(redesign=[],higher=[],phases=[])
    D=clone(states[31]);assert canon(D) in known
    def put():save('g173_results.json',out)
    for r in roots:
        u=clone(r['root']);seen=set()
        for i,p in enumerate(r['split_trace'][:-1],1):
            u.rewrite(*p)
            if i not in (1,3,6,9,12,15):continue
            assert len(components(u))==1
            key=canon(u)
            if key in seen:continue
            seen.add(key);T,_=product(u,D);z=screen(u,T,4);z.update(label=r['label'],prefix=i,root=u.state());out['redesign'].append(z);put();print('screen',r['label'],i,z['root_propagation_passed'],z['excluded_by_compatibility'],flush=True)
    seen={canon(clone(states[i])) for i in (31,20,28)}
    for i in sorted(range(len(states)-1),key=lambda i:(phi(clone(states[i])),len(clone(states[i]).agents),i)):
        d=clone(states[i]);c=canon(d)
        if c in seen:continue
        seen.add(c);assert c in known;out['phases'].append(dict(index=i,population=len(d.agents),potential=phi(d)))
        if len(out['phases'])==4:break
    for r in roots:
        pool=[z for z in out['redesign'] if z['label']==r['label']]
        def rank(z):
            bad=sum(x['full']['status']=='excluded' for x in z['single'])+sum(x['status']=='excluded' for x in z['pairs']+z['joint'])
            return (z['excluded_by_compatibility'],not z['root_propagation_passed'],bad,z['prefix'])
        b=min(pool,key=rank);P=clone(b['root'])
        for i,k in [(31,9),(31,10)]+[(x['index'],4) for x in out['phases'][:2]]:
            d=clone(states[i]);T,_=product(P,d);z=screen(P,T,k);z.update(label=r['label'],prefix=b['prefix'],phase=i);z['solve']=None if z['excluded_by_compatibility'] else solve(P,T,k,1500);out['higher'].append(z);put();print('higher',r['label'],i,k,z['excluded_by_compatibility'],None if z['solve'] is None else z['solve']['stats'],flush=True)
    put();return out
if __name__=='__main__':run()
