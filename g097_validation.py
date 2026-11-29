"""Independent witness replay and local-diamond verification.
No scheduling rule is installed. A graph copy used for a proof is an observer.
"""
import glob,itertools
from collections import Counter
from g097_synthesis import *
from g095_cycle_growth import round_step
from g064_recurrence import verify_mapping

def first_rows():
    return [r for f in sorted(glob.glob(str(ROOT/'g097_tree_*.json'))+[str(ROOT/'g097_mutation.json')]) for r in load(Path(f).name)['rows']]

def prefix(initial,pairs,target):
    v=Universe.from_state(initial);v.capacity=target['capacity'];v.fuel=target['fuel']+len(pairs)
    for p in pairs:v.rewrite(*p)
    assert v.state()==target
    return v

def verify_negative(r,initial=None):
    u=prefix(initial or r['initial'],r['prefix'],r['terminal']);status=r['status']
    if status=='quiescent':assert not u.active_pairs();return len(r['prefix'])
    if status=='directed_growth':
        c=directed_cycle(u);assert c==[tuple(z) for z in r['cycle']];u.capacity=1024;u.fuel=1000000;n=len(u.agents);k=len(c)
        for _ in range(2):c,_=round_step(u,c)
        assert len(u.agents)==n+4*k
    elif status=='embedded_growth':
        p,seq,*_=CAT[r['pump_index']];m={int(a):b for a,b in r['mapping'].items()};assert verify_mapping(p,induced(u,set(m.values())),m)
        u.capacity=1024;u.fuel=1000000;replay(u,p.state(),seq,2,m)
    return len(r['prefix'])

def check_pump(initial,w):
    u=prefix(initial,w['prefix'],w['context']);p=Universe.from_state(w['patch']);m=embedding(p,u);assert m
    # The patch IDs themselves are the original context's selected IDs.
    m={a:a for a in p.agents};assert verify_mapping(p,induced(u,set(m.values())),m)
    v=Universe.from_state(w['context']);rr=replay(v,w['patch'],w['pairs'],w['replay']['rounds'],m)
    assert rr==w['replay'] and rr['increment']==w['increment'];return len(rr['trace'])

def diamond(u):
    count=0
    for p,q in itertools.combinations(u.active_pairs(),2):
        v=Universe.from_state(u.state());w=Universe.from_state(u.state());v.capacity=w.capacity=max(len(u.agents)+4,128);v.fuel=w.fuel=1000000
        v.rewrite(*p);assert q in v.active_pairs();v.rewrite(*q)
        w.rewrite(*q);assert p in w.active_pairs();w.rewrite(*p)
        assert canon(v)==canon(w);count+=1
    return count

def literal(u,expected,limit=200000):
    counts=Counter();nodes=0;diamonds=0
    def rec(v,depth):
        nonlocal nodes,diamonds
        nodes+=1;assert nodes<=limit
        ps=v.active_pairs()
        if not ps:counts[depth]+=1;assert depth==expected;return
        assert depth<expected;diamonds+=diamond(v)
        for p in ps:
            w=Universe.from_state(v.state());w.rewrite(*p);rec(w,depth+1)
    rec(u,0);return dict(paths=sum(counts.values()),nodes=nodes,diamonds=diamonds,depth=expected)

def verify_all():
    rs=first_rows();c=Counter();n=0
    for r in rs:n+=verify_negative(r);c[r['status']]+=1
    ref=load('g097_refinement.json')['rows'];walks=0
    for r in ref:
        for w in r['walks']:n+=verify_negative(w,r['initial']);walks+=1
    recur=load('g097_recurrence_results.json')['rows'];pumps=0;pr=0
    for r in recur:
        u=prefix(r['initial'],r['prefix'],r['entry']);v=prefix(r['entry'],r['period'],r['terminal']);assert canon(u)==canon(v)
        pr+=check_pump(r['entry'],r['larger_patch']);pumps+=1
    for r in load('g097_remaining_results.json')['rows']:
        if r['status']=='larger_pump':pr+=check_pump(r['initial'],r['witness']);pumps+=1
    r=load('g097_last_result.json');pr+=check_pump(r['initial'],r['witness']);pumps+=1
    assert pumps==52 and pr==1984
    return dict(first_pass=dict(c),refinement_walks=walks,prefix_rewrites=n,new_pump_records=pumps,new_pump_rewrites=pr)

def verify_diamonds():
    rows=[r for r in first_rows() if r['status']=='quiescent']
    ref=[dict(initial=r['initial'],**r['walks'][-1]) for r in load('g097_refinement.json')['rows'] if r['status']=='quiescent']
    rng=random.Random(970);sample=rng.sample(rows,128)+rng.sample(ref,32);d=0;states=0;maxlen=0
    for r in sample:
        u=Universe.from_state(r['initial']);u.capacity=256;u.fuel=1000000;maxlen=max(maxlen,len(r['prefix']))
        for p in r['prefix']:d+=diamond(u);states+=1;u.rewrite(*p)
        assert not u.active_pairs()
        # Also test a different deterministic native order, no host graph changes.
        v=Universe.from_state(r['initial']);v.capacity=256;v.fuel=1000000;length=0
        while v.active_pairs():
            v.rewrite(*rng.choice(v.active_pairs()));length+=1;assert length<=len(r['prefix'])
        assert length==len(r['prefix']) and canon(v)==canon(u)
    short=[r for r in rows if 3<=len(r['prefix'])<=6];rng.shuffle(short);out=[]
    for r in short[:24]:
        u=Universe.from_state(r['initial']);u.capacity=128;u.fuel=1000000;out.append(literal(u,len(r['prefix'])))
    return dict(sample=len(sample),prefix_states=states,diamonds=d,max_length=maxlen,literal_cases=len(out),literal_paths=sum(x['paths'] for x in out),literal_nodes=sum(x['nodes'] for x in out),literal_diamonds=sum(x['diamonds'] for x in out))

if __name__=='__main__':
    d=dict(witnesses=verify_all(),diamonds=verify_diamonds());(ROOT/'g097_validation.json').write_text(json.dumps(d,indent=2)+'\n');print(json.dumps(d,indent=2))
