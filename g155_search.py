"""Seeded native search for self-embedding across first component split."""
import json,random,collections
from pathlib import Path
from genesis_kernel import Universe
from g143_guard import clone,components,wires,cut
from g064_recurrence import canon,mapping
from g151_turnover import sub

def load(n):return json.loads(Path(n).read_text())
def setup(u):u.capacity=130;u.fuel=1000000;return u

def random_root(rng,n):
    u=Universe(capacity=130,fuel=1000000)
    for i in range(n):u.new_agent('gamma' if i==0 else 'delta' if i==1 else rng.choice(('gamma','delta')))
    ps=[(a,i) for a in u.agents for i in range(3) if (a,i) not in ((1,0),(2,0))];rng.shuffle(ps);u.connect((1,0),(2,0))
    for x,y in zip(ps[::2],ps[1::2]):u.connect(x,y)
    return u

def mutate(rng,s):
    u=setup(clone(s));ws=wires(u)
    for _ in range(rng.choice((1,1,2,3))):
        (a,b),(c,d)=rng.sample(ws,2);cut(u,a,b);cut(u,c,d)
        if rng.randrange(2):c,d=d,c
        u.connect(a,c);u.connect(b,d);ws=wires(u)
    return u

def search(roots,steps=96):
    rng=random.Random(155002);stats=collections.defaultdict(collections.Counter);witnesses=[];seen=set()
    for idx,(family,root) in enumerate(roots):
        c=stats[family];c['proposed']+=1
        if len(components(root))!=1 or not root.active_pairs():c['rejected']+=1;continue
        root=setup(root);key=canon(root)
        if (family,key) in seen:c['duplicate']+=1;continue
        seen.add((family,key));c['roots']+=1
        for policy in ('oldest','random'):
            u=clone(root);history=collections.defaultdict(list);trace=[];c['trials']+=1
            for t in range(steps+1):
                cs=components(u)
                if len(cs)>1:
                    c['split_trials']+=1
                    parts=[sub(u,g) for g in cs];active=[v for v in parts if v.active_pairs()];c['multi_active_splits']+=len(active)>=2
                    for v in active:
                        for at,s in history[len(v.agents)]:
                            m=mapping(clone(s),v);c['return_comparisons']+=1
                            if m is None:continue
                            others=[p for p in parts if p is not v];c['self_embedding']+=1;c['active_emission']+=any(p.active_pairs() for p in others)
                            witnesses.append(dict(family=family,policy=policy,root=s,trace=trace[at:],final=u.state(),parent_ids=sorted(v.agents),mapping=m,emitted=[dict(ids=sorted(p.agents),active=len(p.active_pairs())) for p in others]));break
                    if len(active)>=2 and c['saved_split']<24:
                        c['saved_split']+=1;witnesses.append(dict(family=family,policy=policy,root=root.state(),trace=trace.copy(),final=u.state(),split_only=True,components=[sorted(g) for g in cs]))
                    break
                if len(u.agents)>128:c['population_limit']+=1;break
                ps=u.active_pairs()
                if not ps:c['inactive_or_empty']+=1;break
                if t==steps:c['step_limit']+=1;break
                if len(u.agents)<=64:history[len(u.agents)].append((t,u.state()))
                p=ps[0] if policy=='oldest' else rng.choice(ps);u.rewrite(*p);trace.append(p);c['steps']+=1
        if (idx+1)%500==0:print(idx+1, sum(x['steps'] for x in stats.values()),sum(x['self_embedding'] for x in stats.values()),flush=True)
    return dict(stats={k:dict(v) for k,v in stats.items()},witnesses=witnesses,steps_per_trial=steps)

def roots():
    rng=random.Random(155001)
    for n in (4,6,8,10,12,16):
        for _ in range(300):yield f'random-{n}',random_root(rng,n)
    for r in load('g150_compartment.json')['rows']:
        for _ in range(8):yield 'mutated-periodic',mutate(rng,r['witness']['initial'])
    f=load('g137_assembly.json')['witnesses']+load('g138_extend.json')['rows']
    for r in f:
        yield 'prepared-fission-control',setup(clone(r['initial']))
        for _ in range(12):yield 'mutated-fission',mutate(rng,r['initial'])
if __name__=='__main__':
    z=search(roots());Path('g155_search.json').write_text(json.dumps(z,indent=2)+'\n');print('FINAL',z['stats'],flush=True)
