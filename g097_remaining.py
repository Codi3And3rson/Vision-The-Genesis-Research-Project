"""Target remaining overflow/step-bound cases with larger connected patch searches."""
from g097_recurrence import *

def run():
    eliminated={r['index'] for r in load('g097_recurrence_results.json')['rows']};rows=[];counts=Counter();cache=set()
    for i,r in enumerate(load('g097_deep_results.json')['rows']):
        if i in eliminated:continue
        u=Universe.from_state(r['initial']);u.capacity=1024;u.fuel=1000000;pre=[];tot=Counter();w=None
        for j,q in enumerate([None]+r['prefix'][:40]):
            if q is not None:u.rewrite(*q);pre.append(q)
            if j not in (0,1,2,4,8,16,24,40):continue
            if len(u.agents)>48:break
            w=search_patches(u,maximum=7,steps=20,budget=160,cache=cache);tot.update(w['counts'])
            if w['status']=='pump':
                w['prefix']=pre;w['context']=u.state();w['replay']=replay(u,w['patch'],w['pairs'],8);break
        status='larger_pump' if w and w['status']=='pump' else 'unresolved';counts[status]+=1
        rows.append(dict(index=i,initial=r['initial'],meta=r['meta'],status=status,counts=dict(tot),**({'witness':w} if status=='larger_pump' else {})))
        print(i,status,dict(tot),flush=True)
    return dict(counts=dict(counts),rows=rows)
if __name__=='__main__':save('g097_remaining_results.json',run())
