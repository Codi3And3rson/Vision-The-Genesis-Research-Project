"""Forest-native synthesis and local passive-shedding prediction."""
from g110_weighted import *
from g064_recurrence import matchings,rooted
from g107_cycles import splice
from itertools import product, permutations
import random

def local_predict(u,pair):
    a,b=pair; dead=set(pair); assert not passive(u)[0]
    slots=[(x,i) for x in pair for i in (1,2)]
    if u.agents[a]!=u.agents[b]:
        f=sum(s not in u.wires for s in slots)
        c=sum(s in u.wires and u.wires[s][1]==0 for s in slots)
        h=sum(s in u.wires and u.wires[s][0] in dead for s in slots)//2
        return f,len(u.active_pairs())-1+c+h
    children={u.wires[s][0] for s in slots if s in u.wires and u.wires[s][1]==0}
    owner={};sizes=Counter()
    for v in u.agents.keys()-dead:
        x=v
        while x not in children:
            q=u.wires[x,0]
            if q[1]==0:x=None;break
            x=q[0]
        owner[v]=x
        if x is not None:sizes[x]+=1
    new={};count=0
    for x,y in splice(u,pair):
        new[x]=y;new[y]=x;count+=x[1]==y[1]==0
    links={}
    for x in children:
        q=new.get((x,0))
        links[x]=None if q is None else 0 if q[1]==0 else owner[q[0]] or 0
    shed=0
    for x in children:
        y=x;seen=set()
        while y not in (None,0) and y not in seen:seen.add(y);y=links[y]
        if y!=0:shed+=sizes[x]
    return shed,len(u.active_pairs())-1+count

def forest_exact(n,closed=False):
    seen=set()
    for a in range(1,n//2+1):
        roots=2*a;slots=[(v,i) for v in range(1,n+1) for i in (1,2)]
        for parents in permutations(slots,n-roots):
            par=dict(zip(range(roots+1,n+1),parents));valid=True
            for x in par:
                v=x;chain=set()
                while v in par:
                    if v in chain:valid=False;break
                    chain.add(v);v=par[v][0]
                if not valid:break
            if not valid:continue
            left=[s for s in slots if s not in parents]
            for edges in matchings(left,not closed):
                for kinds in product(('gamma','delta'),repeat=n):
                    if any(kinds[i]>kinds[i+1] for i in range(0,roots,2)):continue
                    u=Universe(capacity=8192,fuel=1000000)
                    for k in kinds:u.new_agent(k)
                    for x in range(1,roots,2):u.connect((x,0),(x+1,0))
                    for x,s in par.items():u.connect((x,0),s)
                    for x,y in edges:u.connect(x,y)
                    k=canon(u)
                    if k not in seen:seen.add(k);yield u

def forest_sample(n,attempts,seed):
    rng=random.Random(seed);seen=set()
    for i in range(attempts):
        a=rng.randint(1,n//2);u=Universe(capacity=8192,fuel=1000000)
        for _ in range(n):u.new_agent(rng.choice(('gamma','delta')))
        for x in range(1,2*a+1,2):u.connect((x,0),(x+1,0))
        slots=[(x,p) for x in range(1,2*a+1) for p in (1,2)]
        for x in range(2*a+1,n+1):
            s=rng.choice(slots);slots.remove(s);u.connect((x,0),s);slots.extend([(x,1),(x,2)])
        rng.shuffle(slots);density=(1.,1.,.85,.65)[i%4];bias=(0,1,-1)[(i//4)%3]
        while slots:
            x=slots.pop()
            if not slots or rng.random()>density:continue
            options=[y for y in slots if sign(u.agents[x[0]],x[1])*sign(u.agents[y[0]],y[1])==bias] if bias else slots
            y=rng.choice(options or slots);slots.remove(y);u.connect(x,y)
        assert not passive(u)[0]
        k=canon(u)
        if k not in seen:seen.add(k);yield u

def observe(u,p):
    w=clone(u);pred,ap=local_predict(u,p);rule=w.rewrite(*p);z,f,_=core_forest(w)
    assert pred==len(f) and ap==len(w.active_pairs())==len(z.active_pairs()),(u.state(),p,pred,len(f),ap,len(w.active_pairs()))
    return z,pred,rule

def path(u,steps=80,bound=64):
    v=clone(u);seen={};trace=[];weight=0;peak=len(v.agents)
    for i in range(steps+1):
        k=canon(v)
        if k in seen:
            j,w=seen[k];return dict(status='positive_return' if weight>w else 'zero_return',trace=trace,cycle_start=j,weight=weight-w,terminal=v.state(),peak=peak)
        seen[k]=(i,weight);ps=v.active_pairs()
        if not ps:return dict(status='terminal',trace=trace,terminal=v.state(),peak=peak)
        if mixed_cycle(v):return dict(status='flow_growth',trace=trace,terminal=v.state(),peak=peak)
        if i==steps or len(v.agents)>bound:break
        p=min(ps,key=lambda p:(local_predict(v,p)[0],v.agents[p[0]]!=v.agents[p[1]],p))
        v,w,rule=observe(v,p);trace.append([list(p),w,rule]);weight+=w;peak=max(peak,weight+len(v.agents))
    return dict(status='budget',trace=trace,terminal=v.state(),peak=peak)

def features(u):
    d,f=defect(u);a=u.active_pairs();sz=core_forest(u)[2]
    out=Counter(N=len(u.agents),gamma=sum(k=='gamma' for k in u.agents.values()),delta=sum(k=='delta' for k in u.agents.values()),Dplus=d[0],Dminus=d[1],Fplus=f[0],Fminus=f[1],active=len(a),depth_sum=0,leaves=0,tree_sq=sum(x*x for x in sz.values()))
    for x,y in a:out['pair_'+ '-'.join(sorted((u.agents[x],u.agents[y])))]+=1
    for x in u.agents:
        v=x;dep=0
        while u.wires[v,0][1]!=0:v=u.wires[v,0][0];dep+=1
        out['depth_sum']+=dep;out['leaves']+=not any((x,i) in u.wires and u.wires[x,i][1]==0 for i in (1,2))
    return out

def run(n,mode,attempts=0):
    gen=forest_exact(n,mode=='closed') if mode!='sample' else forest_sample(n,attempts,111000+n)
    c=Counter();edges=Counter();samples={};rows=[];rank={};rank_witness=None
    for u in gen:
        c['roots']+=1;d,f=defect(u);both=all(d);c['both_defects']+=both;c['closed']+=not sum(f);c['initial_flow_growth']+=bool(mixed_cycle(u));c['connected']+=len(rooted(u,1)[1])==n
        before=features(u);zero=[]
        for p in u.active_pairs():
            v,w,rule=observe(u,p);edges[rule,'zero' if w==0 else 'positive']+=1;c['edge_checks']+=1
            if w==0:
                zero.append(rule);after=features(v);keys=sorted(before.keys()|after.keys());change={k:after[k]-before[k] for k in keys if after[k]!=before[k]};k=tuple(sorted(change.items()));neg=tuple((x,-y) for x,y in k)
                if rank_witness is None and neg in rank and k:rank_witness=[rank[neg],dict(initial=u.state(),pair=p,terminal=v.state(),change=change)]
                if rank_witness is None:rank.setdefault(k,dict(initial=u.state(),pair=p,terminal=v.state(),change=change))
        c['zero_create_roots']+='gamma-delta' in zero;c['zero_ann_roots']+=any(r!='gamma-delta' for r in zero);c['both_zero_rules']+='gamma-delta' in zero and any(r!='gamma-delta' for r in zero)
        r=path(u);c[r['status']]+=1
        if both:c['both_'+r['status']]+=1
        row=dict(initial=u.state(),**r);rows.append(row);samples.setdefault(r['status'],row)
    return dict(n=n,mode=mode,attempts=attempts,stats=dict(c),edges=[list(k)+[v] for k,v in sorted(edges.items())],examples=samples,rank_witness=rank_witness,rows=rows)

if __name__=='__main__':
    import sys
    n=int(sys.argv[1]);mode=sys.argv[2];r=run(n,mode,int(sys.argv[3]) if len(sys.argv)>3 else 0);write(f'g111_forest_{n}_{mode}.json',r);print(n,mode,r['stats'],r['edges'],bool(r['rank_witness']),flush=True)
