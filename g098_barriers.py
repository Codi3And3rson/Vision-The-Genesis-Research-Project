"""Color-preserving reductions: exact normal-form barriers and constructive pump tests.
No kernel modifications; capacity and step bounds are observer limits only.
"""
from collections import Counter
import json,random,itertools
from genesis_kernel import Universe,ARITY
from g064_recurrence import canon,rooted,native_step
from g095_cycle_growth import directed_cycle,round_step
from g096_pumping import induced,embedding,replay

def load(f):
    with open(f) as h:return json.load(h)
def save(f,v):
    with open(f,'w') as h:json.dump(v,h,separators=(',',':'))
def kind(u,p):return frozenset(u.agents[x] for x in p)
def allowed(u,p,color):return color not in kind(u,p) or kind(u,p)=={'gamma','delta'}
def count(u,color):return sum(k==color for k in u.agents.values())
def other(color):return 'delta' if color=='gamma' else 'gamma'
def bound_steps(u,color,cap):
    # P=3*opposite+epsilon. Mixed +3, other eligible rewrites decrease P by >=2.
    m=cap-count(u,color);return m+(3*count(u,other(color))+count(u,'epsilon')+3*m)//2

def pump_records():
    for f in ('g096_pumping.json','g096_small_pumps.json','g096_small_refined.json','g097_recurrence_results.json','g097_remaining_results.json','g097_last_result.json'):
        d=load(f)
        for i,r in enumerate(d.get('rows',[d])):
            w=r.get('larger_patch',r.get('witness',r))
            if not w or 'patch' not in w:continue
            yield f,i,w

def catalogue():
    c={};stats=Counter();records=[]
    for f,i,w in pump_records():
        a=Universe.from_state(w['patch']);u=Universe.from_state(a.state());rs=[u.rewrite(*p) for p in w['pairs']];m=embedding(a,u);assert m and len(u.agents)-len(a.agents)==w['increment']>0
        ds={color:count(u,color)-count(a,color) for color in ('gamma','delta','epsilon')}
        colors=[color for color in ('gamma','delta') if not any(s in (color+'-'+color,color+'-epsilon') for s in rs)]
        stats['records']+=1;stats['mixed_only']+=set(rs)=={'gamma-delta'};stats['gamma_preserving']+='gamma' in colors;stats['delta_preserving']+='delta' in colors;stats['neither']+=not colors
        records.append(dict(file=f,index=i,rules=rs,delta=ds,preserved=colors))
        k=canon(a)
        if k not in c:c[k]=[]
        # Keep at most one certificate per eligibility class per motif.
        if not any(set(v['colors'])==set(colors) for v in c[k]):
            root=next(x for p in a.active_pairs() if kind(a,p)=={'gamma','delta'} for x in p if a.agents[x]=='gamma')
            code,order=rooted(a,root)
            c[k].append(dict(patch=a.state(),pairs=w['pairs'],colors=colors,code=code,order=order,increment=w['increment'],file=f,index=i))
    return [v for vs in c.values() for v in vs],dict(stats,distinct=len(c)),records
CAT,STATS,RECORDS=catalogue()

def match(u,entry,roots):
    code,order=entry['code'],entry['order']
    if len(code)>len(u.agents):return
    for a in roots:
        ids=[a];rev={a};ok=True
        for j,row in enumerate(code):
            if j>=len(ids):ok=False;break
            for port,(k,q) in enumerate(row[1:]):
                if k<0:continue
                z=u.wires.get((ids[j],port))
                if z is None or z[1]!=q or u.agents[z[0]]!=code[k][0]:ok=False;break
                if k<len(ids):
                    if ids[k]!=z[0]:ok=False;break
                elif k==len(ids) and z[0] not in rev:ids.append(z[0]);rev.add(z[0])
                else:ok=False;break
            if not ok:break
        if ok and not any(u.wires.get((ids[j],port),(None,None))[0] in rev for j,row in enumerate(code) for port,(k,q) in enumerate(row[1:]) if k<0):return dict(zip(order,ids))

def find(u,color):
    roots=[x for p in u.active_pairs() if kind(u,p)=={'gamma','delta'} for x in p if u.agents[x]=='gamma']
    if not roots:return
    for i,e in enumerate(CAT):
        if color not in e['colors']:continue
        m=match(u,e,roots)
        if m:return i,m

def saturate(initial,color,cap=64,steps=128,mode='mixed',screen=True):
    u=Universe.from_state(initial);u.capacity=max(cap+2,len(u.agents)+2);u.fuel=1000000
    start=u.state();prefix=[];rules=Counter();peak=len(u.agents);initial_count=count(u,color);p0=3*count(u,other(color))+count(u,'epsilon');non=0;mixed=0
    for t in range(steps+1):
        ps=u.active_pairs();eligible=[p for p in ps if allowed(u,p,color)]
        assert count(u,color)==initial_count+mixed
        assert 3*count(u,other(color))+count(u,'epsilon')<=p0+3*mixed-2*non
        hit=None;cy=None
        if not eligible:status='barrier' if ps else 'normal_form';break
        if screen:
            cy=directed_cycle(u)
            if cy:status='directed_growth';break
            hit=find(u,color)
            if hit:status='one_color_pump';break
        if len(u.agents)>cap:status='overflow';break
        if t==steps:status='step_bound';break
        p=min(eligible,key=lambda p:((kind(u,p)=={'gamma','delta'})==(mode=='cleanup'),p));r=u.rewrite(*p);prefix.append(p);rules[r]+=1;peak=max(peak,len(u.agents))
        if r=='gamma-delta':mixed+=1
        else:non+=1
    out=dict(status=status,color=color,prefix=prefix,terminal=u.state(),rules=dict(rules),peak=peak,protected_start=initial_count,protected_end=count(u,color),step_bound_for_population=bound_steps(Universe.from_state(start),color,cap))
    if status=='directed_growth':out['cycle']=cy
    if status=='one_color_pump':out['catalogue_index'],out['mapping']=hit
    return out

def alternate(initial,cap=64,steps=128,phases=12,color='gamma'):
    start=Universe.from_state(initial);u=start.state();seen={};out=[]
    for i in range(phases):
        k=(color,canon(Universe.from_state(u)))
        if k in seen:return dict(status='alternating_recurrence',first_phase=seen[k],phases=out,terminal=u)
        seen[k]=i;a=saturate(u,color,cap,steps);out.append(a);u=a['terminal']
        if a['status']!='barrier':return dict(status=a['status'],phases=out,terminal=u)
        color=other(color)
    return dict(status='phase_bound',phases=out,terminal=u)

def initial_records():
    for i,r in enumerate(load('g095_cycle_growth.json')):yield 'G095',i,r['initial']
    for i,r in enumerate(load('g097_recurrence_results.json')['rows']):yield 'G097',i,r['entry']

def barrier_candidates(n,attempts,seed,color):
    """Construct a sole active same-color gate exposing a mixed pair by annihilation.
    Other ports attached by connected tree growth and optional non-PP wires.
    All graph construction precedes execution.
    """
    rng=random.Random(seed);seen=set();oc=other(color)
    for t in range(attempts):
        kinds=[color,color,color,oc]+[rng.choice((color,oc,'epsilon') if t%3==0 else (color,oc)) for _ in range(n-4)]
        u=Universe(capacity=128,fuel=1000000)
        for k in kinds:u.new_agent(k)
        u.connect((1,0),(2,0));u.connect((1,1),(3,0));u.connect((2,2 if color=='gamma' else 1),(4,0))
        avail=[(a,p) for a in range(1,5) for p in range(ARITY[u.agents[a]]+1) if (a,p) not in u.wires]
        for a in range(5,n+1):
            options=[(x,(a,p)) for x in avail for p in range(ARITY[u.agents[a]]+1) if x[1]!=0 or p!=0]
            if not options:break
            x,y=rng.choice(options);u.connect(x,y);avail.remove(x);avail.extend((a,p) for p in range(ARITY[u.agents[a]]+1) if p!=y[1])
        else:
            for _ in range(rng.randrange(len(avail)//2+1)):
                pairs=[(a,b) for a,b in itertools.combinations(avail,2) if a[1]!=0 or b[1]!=0]
                if not pairs:break
                a,b=rng.choice(pairs);u.connect(a,b);avail.remove(a);avail.remove(b)
            assert u.active_pairs()==[(1,2)]
            v=Universe.from_state(u.state());v.rewrite(1,2);assert (3,4) in v.active_pairs()
            k=canon(u)
            if k not in seen:seen.add(k);yield u,dict(n=n,attempt=t,color=color)
