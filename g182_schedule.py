"""Unrestricted scheduling diagnostic: exact target at any event boundary, no output protection."""
import collections,random,json
from g182_research import *

def run():
    rows=[];stats=collections.Counter()
    for i,item in enumerate(read('g174_daughters.json')['rows']):
        orig=Universe.from_state(item['root']);q,r=quote(orig);u=Universe(capacity=30000,fuel=1000000);m=attach(u,q);c,_,_=context(u,len(orig.agents));u.connect((m[r],0),(c,0));initial=u.state();n=len(orig.agents)
        for j,policy in enumerate(('min','max','random')):
            v=Universe.from_state(initial);rng=random.Random(182100+3*i+j);trace=[];hit=None;status='step_cap';peak=len(v.agents)
            for k in range(2*(24*n-1)+1):
                if len(v.agents)==n and mapping(orig,v):hit=k;status='exact_target';break
                ps=v.active_pairs()
                if not ps:status='normal';break
                if len(v.agents)>2000:status='population_cap';break
                if k==2*(24*n-1):break
                p=ps[0] if policy=='min' else ps[-1] if policy=='max' else rng.choice(ps);v.rewrite(*p);trace.append(p);peak=max(peak,len(v.agents));assert not free(v)
            stats.update(trials=1,steps=len(trace),**{status:1});rows.append(dict(label=item['label'],policy=policy,initial=initial,trace=trace,final=v.state(),status=status,hit=hit,peak=peak))
    return dict(stats=dict(stats),rows=rows)
if __name__=='__main__':
    d=run();open('g182_schedule.json','w').write(json.dumps(d,separators=(',',':'))+'\n');print(d['stats'])
