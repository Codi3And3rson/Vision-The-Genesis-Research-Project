"""Native dependency transfer and simultaneous annihilation observer (binary only)."""
from g111_forest import *
from itertools import combinations

def owners(u):
    assert not passive(u)[0]
    roots={x:tuple(p) for p in u.active_pairs() for x in p};out={}
    for a in u.agents:
        x=a
        while x not in roots:x=u.wires[x,0][0]
        out[a]=roots[x]
    return out

def transfer(u,p,v):
    before=owners(u);after=owners(v);stable=set(u.active_pairs())&set(v.active_pairs());p=tuple(p)
    assert all(after[a]==r for a,r in before.items() if r in stable)
    return Counter(after[a] for a,r in before.items() if r==p and a in after and after[a] in stable)

def batch_predict(u,ps):
    """Splice all selected annihilators simultaneously; no native calls."""
    dead={x for p in ps for x in p};assert len(dead)==2*len(ps)
    mates={}
    for a,b in ps:
        k=u.agents[a];assert k==u.agents[b] and u.wires[a,0]==(b,0)
        for i,j in ((1,2),(2,1)) if k=='gamma' else ((1,1),(2,2)):
            mates[a,i]=b,j;mates[b,j]=a,i
    v=project(u,dead)
    for x in sorted(mates):
        e=u.wires.get(x)
        if e is None or e[0] in dead:continue
        y=x;seen=set()
        while True:
            assert y not in seen;seen.add(y);q=u.wires.get(mates[y])
            if q is None:break
            if q[0] not in dead:
                if e<q:v.connect(e,q)
                break
            y=q
    return v,passive(v)[0]

def batch_check(u,ps):
    predicted,dead=batch_predict(u,ps);a=clone(u);b=clone(u);loss=[]
    for p in ps:
        a.rewrite(*p);loss.append(len(passive(a)[0]))
    for p in reversed(ps):b.rewrite(*p)
    assert a.agents==b.agents==predicted.agents and a.wires==b.wires==predicted.wires
    assert dead==passive(a)[0]==passive(b)[0] and loss==sorted(loss)
    return a,dead,loss

def targeted(n,attempts,seed):
    """Two detached child trees redirected to occupied slots of two mixed pairs."""
    rng=random.Random(seed);seen=set()
    for i in range(attempts):
        u=Universe(capacity=8192,fuel=1000000);k=rng.choice(('gamma','delta'))
        for t in (k,k,'gamma','delta','gamma','delta')+tuple(rng.choice(('gamma','delta')) for _ in range(n-6)):u.new_agent(t)
        for a in (1,3,5):u.connect((a,0),(a+1,0))
        for j,(p,q) in enumerate(((1,2),(2,1)) if k=='gamma' else ((1,1),(2,2))):
            u.connect((1,p),(7+j,0));target=rng.choice((3+2*j,4+2*j));u.connect((2,q),(target,rng.randint(1,2)))
        slots=[(a,p) for a in range(1,9) for p in (1,2) if (a,p) not in u.wires]
        for a in range(9,n+1):
            s=rng.choice(slots);slots.remove(s);u.connect((a,0),s);slots.extend([(a,1),(a,2)])
        rng.shuffle(slots)
        while slots:
            x=slots.pop()
            if not slots or (i%4==0 and rng.random()<.15):continue
            y=rng.choice(slots);slots.remove(y);u.connect(x,y)
        assert not passive(u)[0] and not local_predict(u,(1,2))[0]
        key=canon(u)
        if key not in seen:seen.add(key);yield u

def survey(attempts=600):
    stats=Counter();examples={};rows=[]
    for n in (8,10,12,16):
        for u in targeted(n,attempts,112000+n):
            stats['generated']+=1
            if mixed_cycle(u):stats['initial_flow_excluded']+=1;continue
            if not all(defect(u)[0]):stats['one_sided_excluded']+=1;continue
            v,w,rule=observe(u,(1,2));m=transfer(u,(1,2),v);assert w==0 and len(m)==2 and sum(m.values())>=2
            stats['qualified']+=1;stats['transferred_agents']+=sum(m.values())
            nexts=[]
            for p in v.active_pairs():
                if p not in m:continue
                z,w,rule=observe(v,p);stats['receiver_options']+=1;stats['receiver_zero']+=w==0
                if w==0:nexts.append(p)
            if len(nexts)==2:
                a=clone(v);b=clone(v)
                for p in nexts:a.rewrite(*p)
                for p in reversed(nexts):b.rewrite(*p)
                assert canon(a)==canon(b);f=passive(a)[0];assert not f
                stats['coupled_zero_three_steps']+=1
                if not mixed_cycle(a):stats['coupled_no_flow']+=1
                examples.setdefault('coupled',dict(initial=u.state(),pairs=[[1,2]]+[list(p) for p in nexts],terminal=a.state()))
            r=path(u);stats[r['status']]+=1
            rows.append(dict(initial=u.state(),transfer=[[list(p),x] for p,x in sorted(m.items())],receivers=[list(p) for p in nexts],classification=r))
    return dict(stats=dict(stats),examples=examples,rows=rows)

def batch_survey():
    from g111_validate import records
    c=Counter();examples={}
    for name,i,r in records():
        u=clone(r['initial']);ps=[p for p in u.active_pairs() if u.agents[p[0]]==u.agents[p[1]] and not local_predict(u,p)[0]]
        for a,b in combinations(ps,2):
            v,f,loss=batch_check(u,(a,b));c['pairs']+=1;c['joint_zero' if not f else 'joint_positive']+=1
            if f:
                assert loss[0]==0 and loss[1]>0
                k='trap';c['stranded_agents']+=len(f)
                if k not in examples or len(u.agents)<len(examples[k]['initial']['agents']):examples[k]=dict(initial=u.state(),pairs=[list(a),list(b)],terminal=v.state(),passive=sorted(f))
        if len(ps)>=3:
            v,f,loss=batch_check(u,tuple(ps));c['larger_batches']+=1;c['larger_positive']+=bool(f)
    return dict(stats=dict(c),examples=examples)

if __name__=='__main__':
    import sys
    mode=sys.argv[1];r=survey(int(sys.argv[2]) if len(sys.argv)>2 else 600) if mode=='target' else batch_survey();write('g112_'+mode+'.json',r);print(mode,r['stats'],flush=True)
