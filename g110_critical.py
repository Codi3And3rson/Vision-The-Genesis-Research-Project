"""Critical equality synthesis and exact macro witnesses; unchanged kernel."""
from g109_boundary import *
from g106_macro import read,write
from g064_recurrence import rooted
from genesis_kernel import Universe
import random

def candidates(n,j,attempts,seed):
    rng=random.Random(seed);seen=set()
    for i in range(attempts):
        u=Universe(capacity=8192,fuel=1000000);k=('gamma','delta')[i%2]
        for _ in range(2):u.new_agent(k)
        u.connect((1,0),(2,0));slots=[((1,1),(2,2)),((1,2),(2,1))] if k=='gamma' else [((1,1),(2,1)),((1,2),(2,2))]
        rng.shuffle(slots);roots=[];pending=[]
        for z,(x,y) in enumerate(slots):
            if rng.randrange(2):x,y=y,x
            if z<j:
                g=u.new_agent('gamma');d=u.new_agent('delta');roots.append((g,d));u.connect(x,(g if k=='gamma' else d,0));u.connect(y,(d if k=='gamma' else g,0))
            else:pending.extend((x,y))
        def extend(a):
            b=u.new_agent(u.agents[a]);u.connect((a,rng.choice([p for p in (1,2) if (a,p) not in u.wires])),(b,0));return b
        if j==1:extend(rng.choice(roots[0]))
        if j==2:
            mode=(i//2)%3
            if mode==0:
                for r in roots:extend(rng.choice(r))
            elif mode==1:extend(extend(rng.choice(rng.choice(roots))))
            else:
                (g,d),(h,e)=roots
                for p in (1,2):u.connect((d,p),(h,p))
        if len(u.agents)>n:continue
        while len(u.agents)<n:u.new_agent(rng.choice(('gamma','delta')))
        for x in pending:
            fs=[(a,p) for a,t in u.agents.items() if a>2 for p in range(3) if (a,p) not in u.wires and sign(t,p)==(1 if k=='gamma' else -1)]
            if not fs:break
            u.connect(x,rng.choice(fs))
        else:
            fs=[(a,p) for a in u.agents for p in range(3) if (a,p) not in u.wires];rng.shuffle(fs)
            while len(fs)>1:
                a=fs.pop();qs=[b for b in fs if not(a[1]==b[1]==0 and u.agents[a[0]]!=u.agents[b[0]])]
                if qs and (i%3==0 or rng.random()<.8):b=rng.choice(qs);fs.remove(b);u.connect(a,b)
            if len(rooted(u,1)[1])!=n or 0 in defect(u)[0] or frozen(u)[0]:continue
            key=min(rooted(u,a)[0] for a in (1,2))
            if key in seen:continue
            seen.add(key);yield u

def features(u):
    f=Counter(N=len(u.agents),D=sum(defect(u)[0]),F=sum(defect(u)[1]),frozen=len(frozen(u)[0]),active=len(u.active_pairs()))
    for a,k in u.agents.items():
        f['agents_'+k]+=1
        for i in range(3):
            p=(a,i);q=u.wires.get(p);typ=k[0]+str(i)
            if q is None:f['free_'+typ]+=1;continue
            if p>q:continue
            other=u.agents[q[0]][0]+str(q[1]);f['wire_'+'_'.join(sorted((typ,other)))]+=1
            if sign(k,i)==sign(u.agents[q[0]],q[1]):f['defect_principal_ends']+=(i==0)+(q[1]==0)
            elif k==u.agents[q[0]]:f['mono_edges']+=1
            else:f['cross_directed']+=1
    r=profile(u)
    if r:
        _,v,_,src,sink,out,pre,post=r;f['path_length']=sum(pre[a]*post[a] for a in v.agents);f['paths']=r[0]['paths']
        for a,k in v.agents.items():f['path_length_'+k]+=pre[a]*post[a]
    return f

def delta(u,v):
    a,b=features(u),features(v);return {k:b[k]-a[k] for k in sorted(a.keys()|b.keys()) if b[k]!=a[k]}

def run(n,j,attempts):
    rows=[];stats=Counter();seen=set()
    for u in candidates(n,j,attempts,110000+n*10+j):
        stats['layouts']+=1;r=verify(u,(1,2));stats[r['status']]+=1
        if r['status']!='finite':continue
        stats['neutral']+=r['delta_potential']==0
        if (r['mixed_pairs'],r['cost'],r['delta_defects'])!=(j,2*j,1-2*j):continue
        v=clone(r['normal']);key=(canon(u),canon(v))
        if key in seen:continue
        seen.add(key);stats['critical']+=1;stats['new_frozen']+=bool(frozen(v)[0]);rows.append(dict(initial=u.state(),pairs=[(1,2)]+r['pairs'],terminal=v.state(),j=j,changes=delta(u,v)))
    return dict(n=n,j=j,attempts=attempts,stats=dict(stats),rows=rows)
if __name__=='__main__':
    import sys
    n,j,a=map(int,sys.argv[1:]);r=run(n,j,a);write(f'g110_critical_{n}_{j}.json',r);print(n,j,r['stats'],flush=True)
