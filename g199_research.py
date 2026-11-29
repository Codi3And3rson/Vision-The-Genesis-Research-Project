"""G-199: six-rule causal quota frontiers and matched productive graft redesign.
All candidate graph modifications occur before native execution. Observer-side
birth dependencies are necessary, not sufficient, enabling conditions.
"""
from g198_research import *
from g198_research import exact_cut, propagate, counts, fits
from g194_audit import lineage_cert
R6=('gamma-delta','gamma-gamma','delta-delta','epsilon-epsilon','gamma-epsilon','delta-epsilon')

def kind6(u,p):
    a,b=sorted(u.agents[x] for x in p)
    return R6.index(a+'-'+b if a==b or a=='gamma' else b+'-'+a if b=='gamma' else 'delta-epsilon')

def quotas6(a,b,L):
    g,d,e=(y-x for x,y in zip(a,b));out=[]
    for m in range(L+1):
        for rg in range(L-m+1) if a[2] else (0,):
            for rd in range(L-m-rg+1) if a[2] else (0,):
                x=(m-g-rg,m-d-rd,rg+rd-e)
                if min(x)<0 or any(v%2 for v in x):continue
                q=(m,x[0]//2,x[1]//2,x[2]//2,rg,rd)
                if sum(q)<=L:out.append(q)
    return out

def frontier6(A,q,cap=800,popcap=512):
    reg={};u=Tagged(ready(A.state()),reg);birth={a:0 for a in u.u.agents};rm=[0]*6;events=[];trace=[];deps=[];rounds=[];status='saturated'
    def cone(p):
        dep=birth[p[0]]|birth[p[1]];k=kind6(u.u,p);c=list(counts(dep,rm));c[k]+=1;return dep,k,c
    while True:
        ps=[p for p in u.u.active_pairs() if fits(cone(p)[2],q)]
        if not ps:break
        if len(events)+len(ps)>cap or len(u.u.agents)+2*len(ps)>popcap:status='capped';break
        for p in ps:
            dep,k,c=cone(p);assert fits(c,q);i=len(events);n=u.u.next_id;e=u.step(p);events.append(e);trace.append(list(p));deps.append(dep);rm[k]|=1<<i
            for a in p:del birth[a]
            for a in range(n,u.u.next_id):birth[a]=dep|1<<i
        rounds.append(len(events))
    blocked=[dict(event=list(u.event(p)),counts=cone(p)[2],eligible=fits(cone(p)[2],q)) for p in u.u.active_pairs()]
    return dict(quota=list(q),initial=ready(A.state()).state(),trace=trace,rounds=rounds,events=[list(e) for e in events],deps=[hex(x) for x in deps],rule_masks=[hex(x) for x in rm],final=u.u.state(),status=status,blocked=blocked,counts=list(counts((1<<len(events))-1,rm))),reg

def union6(f,pr,cap=12000):
    # Unlike binary-only cones, erasure creates epsilon agents; all six rules
    # are tracked. Each selected event includes its own bit and all birth ancestors.
    assert f['status']=='saturated' and pr['status']=='open'
    rm=list(map(lambda x:int(x,16),f['rule_masks']));deps=list(map(lambda x:int(x,16),f['deps']));q=f['quota'];av=int(pr['available_mask'],16);must=int(pr['mandatory_mask'],16);seen=set();capped=False
    groups=[[d|(1<<i) for i,d in enumerate(deps) if av&rm[k]&(1<<i)] for k in range(6)]
    def visit(mask):
        nonlocal capped
        if mask in seen:return False
        if len(seen)>=cap:capped=True;return False
        seen.add(mask);c=counts(mask,rm)
        if not fits(c,q):return False
        if c==tuple(q):return True
        opts=[]
        for k in range(6):
            if c[k]==q[k]:continue
            g=[mask|d for d in groups[k] if d&~mask and fits(counts(mask|d,rm),q)]
            if len(g)<q[k]-c[k]:return False
            opts.append((len(set(g)),sorted(set(g),key=lambda m:(m.bit_count(),m))))
        for nxt in min(opts)[1]:
            if visit(nxt):return True
            if capped:return False
        return False
    ok=visit(must);return dict(status='relaxed_feasible' if ok else 'capped' if capped else 'quota_impossible',nodes=len(seen))

def solve6(A,T,L,frontcap=800,popcap=512,cutcap=800):
    rows=[]
    for q in quotas6(species(A),species(T),L):
        f,reg=frontier6(A,q,frontcap,popcap);pr=un=x=None;status='capped'
        if f['status']=='saturated':
            pr=propagate(f)
            if pr['status']=='quota_impossible':status='negative'
            else:
                un=union6(f,pr)
                if un['status']=='quota_impossible':status='negative'
                else:
                    x=exact_cut(f,reg,T,pr,cutcap);status='negative' if x['status']=='bounded_negative' else x['status']
        rows.append(dict(frontier=f,propagation=pr,union=un,cut=x,status=status))
    return rows

def graft(A,B,rng):
    v=join(A,B);cs=components(v);assert len(cs)==2
    ea=[e for e in edges(v) if e[0][0] in cs[0]];eb=[e for e in edges(v) if e[0][0] in cs[1]]
    e=rng.choice(ea);f=rng.choice(eb);cut(v,e);cut(v,f)
    if rng.randrange(2):f=f[::-1]
    v.connect(e[0],f[0]);v.connect(e[1],f[1]);return v

def insert_epsilon(P,e,sp,flip):
    v=ready(P.state());cut(v,e);a=v.new_agent(sp);b=v.new_agent('epsilon');v.connect(e[0],(a,1 if flip else 0));v.connect(e[1],(a,0 if flip else 1));v.connect((a,2),(b,0));return v

def profile6(P,roundcap=12,popcap=128):
    u=ready(P.state());root=canon(u);hist={root:0};trace=[];rounds=[];birth={a:0 for a in u.agents};rm=[0]*6;events=[];splits=[];returns=[];status='round_cap'
    for r in range(roundcap):
        ps=u.active_pairs()
        if not ps:status='normal';break
        if len(u.agents)+2*len(ps)>popcap:status='population_cap';break
        for p in ps:
            cs0=components(u);old=next(c for c in cs0 if p[0] in c);dep=birth.pop(p[0])|birth.pop(p[1]);k=kind6(u,p);n=u.next_id;i=len(trace);rule=u.rewrite(*p);assert rule==R6[k];trace.append(list(p));rm[k]|=1<<i
            for a in range(n,u.next_id):birth[a]=dep|1<<i
            cs=components(u);children=[c for c in cs if c&(old-set(p)|set(range(n,u.next_id)))];delta=len(cs)-len(cs0);events.append(dict(rule=k,cone=list(counts(dep,rm)),delta=delta))
            if delta>0:
                assert len(children)==2
                ss=[ready(component(u,c).state()).state() for c in children];splits.append(dict(step=len(trace),children=ss))
                if any(canon(ready(s))==root for s in ss):returns.append(len(trace))
        rounds.append(len(trace))
        if len(u.agents)<=32:
            key=canon(u)
            if key in hist:status='cycle';break
            hist[key]=r+1
    return dict(initial=ready(P.state()).state(),trace=trace,rounds=rounds,events=events,splits=splits,returns=returns,final=u.state(),status=status)

def classify(s):
    v=ready(s);z=scan(v,rounds=12,popcap=128);status='unresolved';c=None
    if not z['final']['agents']:status='extinct'
    elif z['status']=='normal':status='nonempty_normal'
    elif z['status']=='cycle' and len(components(ready(z['final'])))==1:
        c=lineage_cert(z['final'])
        if c:
            w=Universe.from_state(c['initial']);old=set(w.agents)
            for p in c['trace']:w.rewrite(*p)
            # Require connectivity at every interaction, not only round boundaries.
            w=Universe.from_state(c['initial']);ok=True
            for p in c['trace']:
                w.rewrite(*p);ok &= len(components(w))==1
            if ok and not old&set(w.agents) and canon(w)==canon(ready(c['initial'])):status='renewing'
            else:c=None
    return dict(initial=v.state(),screen=z,status=status,recurrence=c)

def run_screen():
    rng=random.Random(199001);cases=read('g197_evidence.json')['rows'];ph=phase_roots();seen=set();rows=[];bank={};attempts=0
    # 96 matched pairs, each a new binary graft and a single epsilon-bearing insertion.
    # The source pool is the unresolved branch of each certified persistent-sibling case.
    for j in range(96):
        for _ in range(1000):
            idx=j%len(cases);A=ready(cases[idx]['case']['A']);B=ready(ph[rng.randrange(len(ph))][2]);P=graft(A,B,rng);attempts+=1
            if len(components(P))!=1 or not P.active_pairs():continue
            k=canon(P)
            if k in seen:continue
            e=rng.choice(edges(P));sp=rng.choice(('gamma','delta'));Q=insert_epsilon(P,e,sp,rng.randrange(2));q=canon(Q)
            if q in seen or not Q.active_pairs():continue
            seen.update((k,q));break
        else:raise RuntimeError(('sample exhausted',j))
        for label,U in [('binary',P),('epsilon',Q)]:
            z=profile6(U);z.update(pair=j,source=cases[idx]['case']['profile'],family=label)
            for s in z['splits']:
                keys=[]
                for child in s['children']:
                    ck=canon(ready(child))
                    if ck not in bank:bank[ck]=dict(index=len(bank),**classify(child))
                    keys.append(bank[ck]['index'])
                s['branches']=keys
            rows.append(z)
        if j%12==11:print('screen pairs',j+1,Counter(r['status'] for r in rows),flush=True)
    return dict(rows=rows,branches=list(bank.values()),attempts=attempts)

if __name__=='__main__':
    z=run_screen();open('g199_screen.json','w').write(json.dumps(z,separators=(',',':'))+'\n')
