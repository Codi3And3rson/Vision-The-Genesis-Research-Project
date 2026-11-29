from g107_inverse_macro import *

def classify_targets():
    data=read('g107_inverse.json');out=[];c=Counter();stats=Counter();bykey={}
    for i,r in enumerate(data['targets']):
        u=clone(r['state']);z=audit(u,bound=128,limit=1500,nsteps=512);c[z['status']]+=1;stats.update(z['stats']);out.append(dict(index=i,initial=u.state(),**z));bykey[canon(u)]=z['status']
    pred=Counter()
    for r in data['rows']:pred[bykey[canon(clone(r['target']))]]+=1
    return dict(counts=dict(c),predecessors=dict(pred),stats=dict(stats),rows=out)

def generate(n,attempts,seed):
    rng=random.Random(seed);seen=set()
    for i in range(attempts):
        u=Universe(capacity=8192,fuel=1000000);k=rng.choice(('gamma','delta'))
        for t in [k,k]+[rng.choice(('gamma','delta')) for _ in range(n-2)]:u.new_agent(t)
        u.connect((1,0),(2,0));fs=[(a,j) for a in (1,2) for j in (1,2)]
        for a in range(3,n+1):
            x=rng.choice(fs);fs.remove(x);j=rng.randrange(3)
            u.connect(x,(a,j));fs.extend((a,h) for h in range(3) if h!=j)
        rng.shuffle(fs);m=len(fs)//2 if i%2==0 else rng.randrange(len(fs)//2+1)
        for x,y in zip(fs[:2*m:2],fs[1:2*m:2]):u.connect(x,y)
        if mixed_pairs(u) or 0 in defect(u)[0]:continue
        if len({u.agents[p[0]] for p in u.active_pairs()})!=1:continue
        if not any((r:=predict(u,p))['mixed'] and r['mode']=='none' for p in u.active_pairs()):continue
        k=canon(u)
        if k in seen:continue
        seen.add(k);yield u

def survey(n,attempts=4000):
    rows=[];c=Counter();stats=Counter();hist=Counter()
    for u in generate(n,attempts,107100+n):
        r=audit(u,bound=96,limit=800,nsteps=256);c[r['status']]+=1;stats.update(r['stats']);rows.append(dict(initial=u.state(),**r))
    return dict(n=n,attempts=attempts,counts=dict(c),stats=dict(stats),rows=rows)
if __name__=='__main__':
    import sys
    if sys.argv[1]=='targets':r=classify_targets();write('g107_target_results.json',r);print(r['counts'],r['predecessors'],r['stats'],flush=True)
    else:
        n=int(sys.argv[1]);r=survey(n);write(f'g107_survey_{n}.json',r);print(n,r['counts'],r['stats'],flush=True)
