"""Exhaustive local labeled matchings, independent of periodic templates."""
from g124_routes import *
from g064_recurrence import matchings
from itertools import product

def experiment():
    c=Counter();hist=Counter()
    for pair in (('gamma','gamma'),('delta','delta'),('gamma','delta')):
        for n in (2,3,4):
            for tail in product(('gamma','delta'),repeat=n-2):
                ps=[(a,i) for a in range(1,n+1) for i in range(3) if (a,i) not in ((1,0),(2,0))]
                for ws in matchings(ps,n<4):
                    u=Universe(capacity=32,fuel=32)
                    for k in pair+tail:u.new_agent(k)
                    u.connect((1,0),(2,0))
                    for x,y in ws:u.connect(x,y)
                    v,z=transition(u,(1,2));c['cases']+=1;c['n'+str(n)]+=1;c[z['rule']]+=1
                    if z['rule']!='gamma-delta':
                        l=sum(oriented(u,w) for w in edges(u))-sum(oriented(v,w) for w in edges(v));r=sum(oriented(v,w) for w in z['outputs']);hist[l,r]+=1
                        for a in z['components']:c['splice_components']+=1;c['one_directed_ancestor']+=a['directed_output'];c['one_ended_components']+=len(a['ends'])==1
    return dict(stats=dict(c),hist=[list(k)+[v] for k,v in sorted(hist.items())])
if __name__=='__main__':
    r=experiment();write('g124_local.json',r);print(r,flush=True)
