"""Re-audit recorded finite phases and replay every restricted growth witness."""
from g098_barriers import *
from g098_refine import refine_last

def normalize_random(initial,color,length,rng):
    u=Universe.from_state(initial);u.capacity=512;u.fuel=1000000;n=0
    while True:
        ps=[p for p in u.active_pairs() if allowed(u,p,color)]
        if not ps:return u,n
        assert n<length,('unexpected longer restricted reduction',length)
        u.rewrite(*rng.choice(ps));n+=1

def audit_phase(initial,a,c,rng):
    color=a['color'];u=Universe.from_state(initial);u.capacity=max(128,len(u.agents)+2);u.fuel=1000000;start=count(u,color);rs=Counter()
    for p in a['prefix']:
        p=tuple(p);assert p in u.active_pairs() and allowed(u,p,color)
        rs[u.rewrite(*p)]+=1;c['prefix_rewrites']+=1
    assert canon(u)==canon(Universe.from_state(a['terminal']))
    assert rs==a['rules'] and count(u,color)==start+rs['gamma-delta']
    s=a['status'];c['phases']+=1;c[s]+=1
    if s in ('normal_form','barrier'):
        assert not any(allowed(u,p,color) for p in u.active_pairs());assert bool(u.active_pairs())==(s=='barrier')
        v,n=normalize_random(initial,color,len(a['prefix']),rng);assert n==len(a['prefix']) and canon(u)==canon(v)
        c['alternate_normalizations']+=1;c['alternate_rewrites']+=n
    elif s in ('directed_growth','one_color_pump'):
        u.capacity=512;u.fuel=1000000;before=count(u,color)
        if s=='directed_growth':
            cy=directed_cycle(u);assert cy==[tuple(p) for p in a['cycle']];logs=[]
            for _ in range(4):cy,log=round_step(u,cy);logs+=log
        else:
            e=CAT[a['catalogue_index']];m={int(k):v for k,v in a['mapping'].items()};assert color in e['colors']
            logs=replay(u,e['patch'],e['pairs'],4,m)['trace']
        assert all(x['rule'] not in (color+'-'+color,color+'-epsilon') for x in logs)
        assert count(u,color)>before;c['growth_replays']+=1;c['growth_rewrites']+=len(logs)
    elif s=='overflow':assert len(u.agents)>48
    else:raise AssertionError(s)
    return a['terminal']

def audit_refined(row,c):
    u=Universe.from_state(row['initial']);u.capacity=512;u.fuel=1000000;color=row['color'];w=row['witness']
    for p in row['prefix']:
        assert allowed(u,p,color);u.rewrite(*p);c['refinement_prefix_rewrites']+=1
    assert canon(u)==canon(Universe.from_state(w['context']))
    before=count(u,color);rr=replay(u,w['patch'],w['pairs'],8)
    assert rr==w['replay'];assert all(x['rule'] not in (color+'-'+color,color+'-epsilon') for x in rr['trace'])
    assert count(u,color)>before;c['new_pumps']+=1;c['new_pump_rewrites']+=len(rr['trace'])

def literal(initial,color,limit=3000):
    c=Counter();leaves=set();u=Universe.from_state(initial);u.capacity=128;u.fuel=1000000
    def rec(v,depth):
        c['visits']+=1
        if c['visits']>limit:raise OverflowError
        ps=[p for p in v.active_pairs() if allowed(v,p,color)]
        if not ps:c['paths']+=1;leaves.add((depth,canon(v)));return
        for a,b in itertools.combinations(ps,2):
            x=Universe.from_state(v.state());y=Universe.from_state(v.state());x.rewrite(*a);y.rewrite(*b)
            assert b in x.active_pairs() and a in y.active_pairs() and allowed(x,b,color) and allowed(y,a,color)
            x.rewrite(*b);y.rewrite(*a);assert canon(x)==canon(y);c['diamonds']+=1
        for p in ps:
            w=Universe.from_state(v.state());w.rewrite(*p);rec(w,depth+1)
    rec(u,0);assert len(leaves)==1;return dict(c)

def validate():
    c=Counter();rng=random.Random(98101);finite=[]
    for r in load('g098_inherited.json')['rows']:
        for color in ('gamma','delta'):audit_phase(r['initial'],r[color],c,rng)
    for n in (6,8,10):
        d=load(f'g098_barrier_{n}.json');gen=[canon(u) for color in ('gamma','delta') for u,m in barrier_candidates(n,d['attempts'],98000+n*10+(color=='delta'),color)]
        assert gen==[canon(Universe.from_state(r['initial'])) for r in d['rows']];c['layouts_reproduced']+=len(gen)
        for r in d['rows']:
            u=r['initial'];prev=None
            for a in r['phases']:
                if prev:assert a['color']==other(prev)
                if a['status'] in ('normal_form','barrier') and len(a['prefix'])<=8:finite.append((u,a['color']))
                u=audit_phase(u,a,c,rng);prev=a['color']
    for r in load('g098_refined.json')['rows']+[load('g098_last.json')]:
        if r['status']=='pump':audit_refined(r,c)
    cc=Counter();rng.shuffle(finite)
    for u,color in finite[:80]:cc.update(literal(u,color))
    c.update({'literal_'+k:v for k,v in cc.items()});c['literal_cases']=80
    save('g098_validation.json',dict(c));print(dict(c),flush=True);return dict(c)
if __name__=='__main__':validate()
