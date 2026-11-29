"""Standalone native constructor reproduction; standard library + founding kernel."""
import json,random
from pathlib import Path
from genesis_kernel import Universe

def connected_parts(u):
    left=set(u.agents);parts=[]
    while left:
        todo=[left.pop()];part=set(todo)
        while todo:
            a=todo.pop()
            for i in range(3):
                b=u.wires.get((a,i))
                if b is not None and b[0] in left:left.remove(b[0]);part.add(b[0]);todo.append(b[0])
        parts.append(part)
    return parts

def run():
    s=json.loads(Path(__file__).with_name('g137_seed.json').read_text());w=s['witness'];u=Universe.from_state(w['initial']);initial=set(u.agents);pop=[len(u.agents)];comps=[len(connected_parts(u))];n=u.next_id;u.rewrite(*w['mixed']);newborns=set(range(n,u.next_id));pop.append(len(u.agents));comps.append(len(connected_parts(u)));assert len(newborns)==4
    for p in w['gates']:
        u.rewrite(*p);pop.append(len(u.agents));comps.append(len(connected_parts(u)))
    assert comps==[1,1,1,2] and pop==[26,28,26,24];assert all(len(p&newborns)==1 for p in connected_parts(u));assert set(u.agents)-initial==set(u.agents)&newborns
    daughter=u.state();m={int(a):b for a,b in w['mapping'].items()};t=Universe.from_state(w['target']);assert u.agents=={m[a]:k for a,k in t.agents.items()} and u.wires=={(m[a],i):(m[b],j) for (a,i),(b,j) in t.wires.items()}
    for p in s['peak_sequence']:u.rewrite(*p)
    assert len(u.agents)==s['product_maximum']==104
    rng=random.Random(137003);v=Universe.from_state(daughter);peak=len(v.agents)
    for _ in range(4096):
        ps=v.active_pairs();assert ps;v.rewrite(*rng.choice(ps));peak=max(peak,len(v.agents));assert len(v.agents)<=s['product_maximum'];assert len(connected_parts(v))==2
    return dict(assembly_population=pop,assembly_components=comps,surviving_shared_births=2,exact_minimum=24,attained_product_maximum=len(u.agents),conservative_root_upper_bound=s['root_upper_bound'],random_steps=4096,random_peak=peak)
if __name__=='__main__':print(json.dumps(run(),indent=2))
