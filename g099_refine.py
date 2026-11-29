from g099_mutual import *
def resolve(mode):
    r=next(r for r in load(f'g099_{mode}_10.json')['rows'] if r['status']=='overflow');a=r['phases'][-1];s=r['initial'] if len(r['phases'])==1 else r['phases'][-2]['terminal'];u=Universe.from_state(s);u.capacity=512;u.fuel=1000000;cache=set()
    for k in range(min(24,len(a['prefix']))+1):
        if k:u.rewrite(*a['prefix'][k-1])
        if k not in (0,1,2,3,4,6,8,12,16,24):continue
        w=search(u,a['color'],8,24,300 if mode=='cleanup' else 350,None if mode=='cleanup' else cache)
        if w['status']=='pump':
            w['context']=u.state();w['replay']=replay(u,w['patch'],w['pairs'],8)
            return dict(initial=s,prefix=a['prefix'][:k],color=a['color'],witness=w)
    raise AssertionError('unresolved')
if __name__=='__main__':
    for mode,f in [('cleanup','g099_refined.json'),('dual','g099_refined_dual.json')]:save(f,resolve(mode))
