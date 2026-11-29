"""Independent local diamond audit for all six native rules, including epsilon."""
from g183_research import *
from itertools import combinations_with_replacement
RULE_PAIRS=[('gamma','gamma'),('delta','delta'),('gamma','delta'),('gamma','epsilon'),('delta','epsilon'),('epsilon','epsilon')]
def run():
    rng=random.Random(183901);stats=collections.Counter();rows=[]
    for a,b in combinations_with_replacement(RULE_PAIRS,2):
        for trial in range(30):
            u=Universe(capacity=64,fuel=64);p=tuple(u.new_agent(s) for s in a);q=tuple(u.new_agent(s) for s in b);u.connect((p[0],0),(p[1],0));u.connect((q[0],0),(q[1],0))
            for i in range(2*(trial%4)):u.new_agent(rng.choice(('gamma','delta','epsilon')))
            ports=free(u);rng.shuffle(ports);assert len(ports)%2==0
            for i in range(0,len(ports),2):u.connect(ports[i],ports[i+1])
            reg={};x=Tagged(u,reg);y=Tagged(u,reg);ex=[x.step(p),x.step(q)];ey=[y.step(q),y.step(p)]
            assert ex==ey[::-1] and x.tagged_state()==y.tagged_state();assert not free(x.u) and not free(y.u)
            stats.update(trials=1,steps=4);rows.append(dict(root=u.state(),p=p,q=q))
    return dict(stats=dict(stats),rows=rows)
if __name__=='__main__':
    z=run();open('g183_commutation.json','w').write(json.dumps(z,separators=(',',':'))+'\n');print(z['stats'])
