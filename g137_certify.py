"""Independent replay, ancestry audit, and exact postconstruction peak attainment."""
import json,random
from collections import Counter
from genesis_kernel import Universe
from g136_product import path_to_max

def clone(s):return Universe.from_state(s.state() if isinstance(s,Universe) else s)
def groups(u):
    unseen=set(u.agents);out=[]
    while unseen:
        x=min(unseen);stack=[x];seen={x}
        while stack:
            x=stack.pop()
            for i in range(3):
                y=u.wires.get((x,i))
                if y and y[0] not in seen:seen.add(y[0]);stack.append(y[0])
        out.append(seen);unseen-=seen
    return out

def check(w,order):
    u=clone(w['initial']);initial=set(u.agents);assert len(groups(u))==1;n=u.next_id;p=tuple(w['mixed']);assert p in u.active_pairs();seq=[p]+[tuple(w['gates'][i]) for i in order];ns=[len(u.agents)];cs=[len(groups(u))];rules=[];births=set();dead=set()
    for k,p in enumerate(seq):
        assert p in u.active_pairs();b=u.next_id;rules.append(u.rewrite(*p));births.update(range(b,u.next_id));dead.update(p);ns.append(len(u.agents));cs.append(len(groups(u)))
        if k==0:assert len(births)==4 and all(len(set(q)&births)==1 for q in w['gates']);assert all(tuple(q) in u.active_pairs() for q in w['gates'])
    assert cs==[1,1,1,2],cs;assert ns==[ns[0],ns[0]+2,ns[0],ns[0]-2];assert rules[0]=='gamma-delta' and all(x==w['species']+'-'+w['species'] for x in rules[1:])
    m={int(x):y for x,y in w['mapping'].items()};v=clone(w['target']);assert u.agents=={m[x]:s for x,s in v.agents.items()} and u.wires=={(m[x],i):(m[y],j) for (x,i),(y,j) in v.wires.items()}
    assert set(u.agents)-initial==births-dead=={m[x] for x in w['newborn_targets']};assert len(births-dead)==2;assert len({u.agents[x] for x in births-dead})==1
    assert all(len(g&(births-dead))==1 for g in groups(u));assert {frozenset(m[x] for x in g) for g in w['groups']}=={frozenset(g) for g in groups(u)}
    return u,dict(sequence=seq,populations=ns,components=cs,rules=rules,births=sorted(births),surviving_births=sorted(births-dead),consumed_births=sorted(births&dead))

def run():
    data=json.load(open('g137_assembly.json'));cores={r['id']:r for r in json.load(open('g136_cores.json'))['rows']};paths={k:path_to_max(v) for k,v in cores.items()};rows=[];seen=set();checks=0
    for w in data['witnesses']:
        u,a=check(w,(0,1));v,b=check(w,(1,0));checks+=2;assert u.agents==v.agents and u.wires==v.wires;ids=tuple(w['core_ids'])
        if ids in seen:continue
        seen.add(ids);seq=[];m={int(x):y for x,y in w['mapping'].items()};peak=len(u.agents)
        for k,group in zip(ids,w['groups']):
            r=cores[k];z=clone(r['min_state']);relabel={a:m[b] for a,b in zip(sorted(z.agents),sorted(group))}
            for pair,births in paths[k]:
                p=tuple(sorted(relabel[x] for x in pair));n=u.next_id;u.rewrite(*p);relabel.update(zip(births,range(n,u.next_id)));seq.append(p);peak=max(peak,len(u.agents));assert peak<=w['product_maximum']
        assert len(u.agents)==w['product_maximum'];rows.append(dict(core_ids=list(ids),assembly=a,alternate=b,peak_sequence=seq,attained=len(u.agents),peak=peak,root_upper_bound=w['root_upper_bound']));print(ids,len(u.agents),len(seq),flush=True)
        if ids==('264','264'):
            seed=dict(witness=w,assembly=a,peak_sequence=seq,product_maximum=w['product_maximum'],root_upper_bound=w['root_upper_bound']);json.dump(seed,open('g137_seed.json','w'),indent=2)
    assert len(seen)==15
    return dict(native_assembly_replays=checks,rows=rows,peak_steps=sum(len(x['peak_sequence']) for x in rows))
if __name__=='__main__':json.dump(run(),open('g137_certify.json','w'),indent=2)
