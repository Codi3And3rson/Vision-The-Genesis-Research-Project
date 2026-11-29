"""Exact commutation-normalized quotient: native annihilation then mixed NF.
Bounds are search budgets only; no native choice is suppressed at a macro node.
"""
from g106_flow import *
from g104_defects import defect
from g096_closure import enumerate_small
from g064_recurrence import rooted
from g102_screen import screen,replay_cert
import random,json,glob
from pathlib import Path

def write(f,r):Path(f).write_text(json.dumps(r,separators=(',',':'))+'\n')
def read(f):return json.loads(Path(f).read_text())

def audit(u,bound=64,limit=128,nsteps=256,check=True):
    root=clone(u);r=normalize(root,steps=nsteps,pop=bound,check=check)
    stats=Counter(normalizations=1,mixed_steps=len(r['pairs']));peak=len(root.agents)+2*len(r['pairs'])
    if r['status']!='mixed_normal':return dict(status=r['status'],prefix=r['pairs'],terminal=r['terminal'],cycle=r.get('cycle'),stats=dict(stats),peak=peak)
    v=clone(r['terminal']);nodes=[v.state()];keys={canon(v):0};parents=[(None,r['pairs'])];edges=[];i=0
    def result(status,j,tail=(),terminal=None,cycle=None,witness=None):
        chunks=[list(tail)];k=j
        while k is not None:
            k,ps=parents[k];chunks.append(ps)
        return dict(status=status,prefix=[p for chunk in chunks[::-1] for p in chunk],terminal=terminal or nodes[j],cycle=cycle,witness=witness,stats=dict(stats),peak=peak,nodes=len(nodes))
    while i<len(nodes):
        v=clone(nodes[i]);ps=v.active_pairs();stats['expanded']+=1
        if not ps:return result('terminal',i)
        assert not mixed_pairs(v)
        if i>=limit:return result('node_budget',i)
        row=[]
        for p in ps:
            w=clone(v);assert w.rewrite(*p) in ('gamma-gamma','delta-delta');stats['annihilations']+=1
            r=normalize(w,steps=nsteps,pop=bound,check=check);stats['normalizations']+=1;stats['mixed_steps']+=len(r['pairs']);peak=max(peak,len(w.agents)+2*len(r['pairs']));tail=[p]+r['pairs']
            if r['status']!='mixed_normal':
                if r['status']=='budget':
                    z=clone(r['terminal']);h=screen(z)
                    if h:return result('catalogue_growth',i,tail,z.state(),witness=h)
                return result(r['status'],i,tail,r['terminal'],r.get('cycle'))
            w=clone(r['terminal']);k=canon(w)
            if k not in keys:keys[k]=len(nodes);nodes.append(w.state());parents.append((i,tail))
            row.append(keys[k])
        edges.append(row);i+=1
    return dict(status='closed_active',stats=dict(stats),peak=peak,nodes=len(nodes),root_prefix=parents[0][1],quotient=nodes,edges=edges)

def generate(n,attempts,seed):
    rng=random.Random(seed);seen=set()
    for i in range(attempts):
        u=Universe(capacity=8192,fuel=1000000)
        # Bias toward both signs of defect, then sample partial/closed topology.
        kinds=['gamma','delta']+[rng.choice(('gamma','delta')) for _ in range(n-2)]
        if i%3==0:kinds=['gamma']*(n//2)+['delta']*(n-n//2);rng.shuffle(kinds)
        for k in kinds:u.new_agent(k)
        g=next(a for a,k in u.agents.items() if k=='gamma');d=next(a for a,k in u.agents.items() if k=='delta');u.connect((g,0),(d,0))
        # tree first so each graph is connected
        attached=[(a,p) for a in (g,d) for p in (1,2)];rest=[a for a in u.agents if a not in (g,d)];rng.shuffle(rest)
        for a in rest:
            x=rng.choice(attached);attached.remove(x);p=rng.randrange(3);u.connect(x,(a,p));attached.extend((a,j) for j in range(3) if j!=p)
        rng.shuffle(attached);m=len(attached)//2 if i%2==0 else rng.randrange(len(attached)//2+1)
        for x,y in zip(attached[:2*m:2],attached[1:2*m:2]):u.connect(x,y)
        if 0 in defect(u)[0]:continue
        k=canon(u)
        if k in seen:continue
        seen.add(k);yield u

def run(us,bound=64,limit=128):
    rows=[];counts=Counter();stats=Counter()
    for u in us:
        r=audit(u,bound,limit);counts[r['status']]+=1;stats.update(r['stats']);rows.append(dict(initial=u.state(),**r))
    return dict(counts=dict(counts),stats=dict(stats),rows=rows)

def inherited():
    for f in sorted(glob.glob('g103_carried_*.json')):
        for r in read(f):
            u=clone(r['initial'])
            if 'epsilon' not in u.agents.values():yield u

if __name__=='__main__':
    import sys
    mode=sys.argv[1]
    if mode=='small':us=(u for n in (2,3,4) for u in enumerate_small(n) if 'epsilon' not in u.agents.values() and 0 not in defect(u)[0])
    elif mode=='inherited':us=inherited()
    else:us=generate(int(mode),int(sys.argv[2]),106000+int(mode))
    r=run(us);write(f'g106_{mode}.json',r);print(mode,r['counts'],r['stats'],flush=True)
