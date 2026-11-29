"""Independent native audit of inverse inference and splice resource bounds."""
from g158_inverse import *
from g155_search import random_root

def sample(w,rng,p):
    z={}
    for a,b in edges(w):
        if rng.random()<p:z[a]=b;z[b]=a
    return z

def run():
    rng=random.Random(158078);stats=collections.Counter();rows=[]
    for k in range(1024):
        u=random_root(rng,rng.choice((2,4,6,8,10,12)));u.capacity=256;u.fuel=1000000
        # Half the fixtures start with same-species active pair.
        if k%2:u.agents[2]=u.agents[1] if k%4==1 else 'delta';u.agents[1]=u.agents[2]
        p=rng.choice(u.active_pairs());v=clone(u);n=v.next_id;rule=v.rewrite(*p);ids=list(range(n,v.next_id));stats['fixtures']+=1;stats[rule]+=1
        for j in range(4):
            w=sample(u.wires,rng,j/3);z=sample(v.wires,rng,(j+1)/4)
            fun=inverse_mixed(w,z,u.agents,p,ids) if ids else inverse_ann(w,z,u.agents,p)
            assert all(u.wires.get(a)==b for a,b in fun.items());stats['inverse_checks']+=1;stats['forced_input_edges']+=len(fun)//2
            if j==3 and ids:assert set(fun.items())=={(a,b) for a,b in u.wires.items() if a not in [(p[0],0),(p[1],0)]};stats['exact_mixed_inverse']+=1
            # Independent deliberately inconsistent output: alter one edge's endpoint to a different endpoint in complete before.
            if j==3 and len(v.wires)>=4:
                a,b=rng.choice(edges(v.wires));c,d=rng.choice([e for e in edges(v.wires) if e!=(a,b)]);bad={a:c,c:a,b:d,d:b}
                try:
                    q=inverse_mixed(u.wires,bad,u.agents,p,ids) if ids else inverse_ann(u.wires,bad,u.agents,p)
                    # For mixed, inverse result must contradict known before, since requested output differs.
                    merge(dict(u.wires),q)
                    raise AssertionError('incorrect output admitted with full input')
                except Conflict:stats['inconsistent_output_rejected']+=1
        if k<12:rows.append(dict(root=u.state(),pair=p,final=v.state(),rule=rule))
    return dict(stats=dict(stats),examples=rows)
if __name__=='__main__':dump('g158_audit.json',run());print(load('g158_audit.json')['stats'])
