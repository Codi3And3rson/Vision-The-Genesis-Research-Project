"""Search for a single fixed, closed three-terminal species-instantiation context.
No global exclusion is claimed: bounded contexts, bounded native normalization.
"""
import random,collections,json,itertools
from genesis_kernel import Universe,ARITY
from g064_recurrence import rooted,matchings

def setup(kinds,edges,bit):
    u=Universe(capacity=128,fuel=200)
    ids=[u.new_agent(s) for s in kinds]
    probes=[u.new_agent('delta') for _ in range(3)]
    for a in probes:u.connect((a,0),(a,1))
    marker=u.new_agent('gamma' if bit else 'epsilon')
    if bit:u.connect((marker,1),(marker,2))
    ports=[(a,p) for a,s in zip(ids,kinds) for p in range(ARITY[s]+1)]+[(a,2) for a in probes]+[(marker,0)]
    for i,j in edges:u.connect(ports[i],ports[j])
    return u,probes,marker

def evaluate(kinds,edges,bit):
    u,probes,marker=setup(kinds,edges,bit);initial=u.state()
    if len(rooted(u,marker)[1])!=len(u.agents):return 'disconnected',None
    trace=[]
    for _ in range(40):
        pairs=u.active_pairs()
        if not pairs:break
        if len(u.agents)>64:return 'population_cap',None
        p=pairs[0];u.rewrite(*p);trace.append(p)
    else:return 'step_cap',None
    live=set(u.agents)-set(probes)
    if len(live)!=1:return 'other_normal',None
    a=next(iter(live));s=u.agents[a]
    if s=='epsilon' or {u.wires.get((a,p)) for p in range(3)}!={(x,2) for x in probes}:return 'other_normal',None
    order=[probes.index(u.wires[a,p][0]) for p in range(3)]
    return s,dict(initial=initial,trace=trace,final=u.state(),probes=probes,output=a,order=order)

def run(samples=18000):
    rng=random.Random(181003);stats=collections.Counter();examples=[];seen=set()
    def test(kinds,edges,category):
        key=(tuple(kinds),tuple(sorted(tuple(sorted(e)) for e in edges)))
        if key in seen:return
        seen.add(key);stats[category]+=1
        a,x=evaluate(*key,0);stats['epsilon_'+a]+=1
        if a!='gamma':return
        b,y=evaluate(*key,1);stats['loop_'+b]+=1
        if b=='delta':
            stats['typed_pair']+=1
            if x['order']==y['order']:
                stats['indexed_pair']+=1
                if len(examples)<8:examples.append(dict(kinds=kinds,edges=edges,epsilon=x,loop=y))
    for n in (1,2):
        for kinds in itertools.product(('gamma','delta'),repeat=n):
            kinds=list(kinds)+['epsilon']*(n%2)
            for edges in matchings(list(range(sum(ARITY[s]+1 for s in kinds)+4)),False):test(kinds,edges,'exhaustive_descriptions')
    for _ in range(samples):
        n=rng.randrange(3,8);kinds=[rng.choice(('gamma','delta')) for _ in range(n)];kinds+=['epsilon']*rng.randrange(3)
        if (sum(ARITY[s]+1 for s in kinds)+4)%2:kinds.append('epsilon')
        ports=list(range(sum(ARITY[s]+1 for s in kinds)+4));rng.shuffle(ports);edges=tuple(tuple(ports[i:i+2]) for i in range(0,len(ports),2));test(kinds,edges,'sampled_descriptions')
    return dict(samples=samples,stats=dict(stats),examples=examples)
if __name__=='__main__':
    d=run();open('g181_marker_search.json','w').write(json.dumps(d,separators=(',',':'))+'\n');print(d['stats'])
