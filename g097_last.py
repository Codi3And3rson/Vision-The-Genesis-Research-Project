from g097_recurrence import *

def run():
    r=load('g097_deep_results.json')['rows'][27];cache=set();counts=Counter();attempts=[]
    for mode in ('mixed','cleanup'):
        u=Universe.from_state(r['initial']);u.capacity=1024;u.fuel=1000000;pre=[]
        for i in range(33):
            if i in (0,1,2,4,8,12,16,24,32) and len(u.agents)<=64:
                w=search_patches(u,maximum=9,steps=32,budget=500,cache=cache);counts.update(w['counts']);attempts.append((mode,i,w['counts']));print(mode,i,w['status'],w['counts'],flush=True)
                if w['status']=='pump':
                    w['prefix']=pre;w['context']=u.state();w['replay']=replay(u,w['patch'],w['pairs'],8)
                    return dict(counts={'larger_pump':1},totals=dict(counts),initial=r['initial'],attempts=attempts,witness=w)
            pairs=u.active_pairs()
            if not pairs:break
            p=min(pairs,key=lambda q:(({u.agents[x] for x in q}=={'gamma','delta'})==(mode=='cleanup'),q));u.rewrite(*p);pre.append(p)
    return dict(counts={'unresolved':1},totals=dict(counts),initial=r['initial'],attempts=attempts)
if __name__=='__main__':save('g097_last_result.json',run())
