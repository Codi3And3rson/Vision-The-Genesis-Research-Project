"""Pump-screened topology synthesis using only the founding native rewrite kernel.
All generation happens before execution. A rejected overflow is not a proof of
unboundedness. A positive closure requires every native successor (no truncation).
"""
import json,random,itertools
from collections import Counter,deque
from pathlib import Path
from genesis_kernel import Universe,ARITY
from g064_recurrence import canon,rooted,native_step
from g095_cycle_growth import directed_cycle
from g096_pumping import embedding,induced,replay
ROOT=Path(__file__).resolve().parent

def load(name):return json.loads((ROOT/name).read_text())

def catalog():
    out={}
    for f in ('g096_pumping.json','g096_small_pumps.json','g096_small_refined.json'):
        for row in load(f)['rows']:
            if row['status']!='pump':continue
            p=Universe.from_state(row['patch']);key=canon(p)
            if key in out:continue
            # anchor at a mixed active pair, not an arbitrary root
            a,b=next((a,b) for a,b in p.active_pairs() if {p.agents[a],p.agents[b]}=={'gamma','delta'})
            if p.agents[a]!='gamma':a,b=b,a
            code,order=rooted(p,a)
            out[key]=(p,row['pairs'],code,order)
    return list(out.values())

CAT=catalog()

def find_pump(u):
    """Match anchored, indexed induced patterns; free ports are interface wildcards."""
    roots=[]
    for a,b in u.active_pairs():
        if {u.agents[a],u.agents[b]}=={'gamma','delta'}:roots.append(a if u.agents[a]=='gamma' else b)
    for i,(p,seq,code,order) in enumerate(CAT):
        if len(p.agents)>len(u.agents):continue
        for a in roots:
            ids=[a];rev={a};ok=True
            for j,row in enumerate(code):
                x=ids[j]
                for port,(k,q) in enumerate(row[1:]):
                    if k<0:continue
                    z=u.wires.get((x,port))
                    if z is None or z[1]!=q or u.agents[z[0]]!=code[k][0]:ok=False;break
                    if k<len(ids):
                        if ids[k]!=z[0]:ok=False;break
                    elif k==len(ids) and z[0] not in rev:ids.append(z[0]);rev.add(z[0])
                    else:ok=False;break
                if not ok:break
            if ok and not any(u.wires.get((ids[j],port),(None,None))[0] in rev for j,row in enumerate(code) for port,(k,q) in enumerate(row[1:]) if k<0):
                return i,dict(zip(order,ids))
    return None

def init(kinds,edges):
    u=Universe(capacity=128,fuel=1000000)
    for k in kinds:u.new_agent(k)
    for a,b in edges:u.connect(a,b)
    u.validate();return u

def generate(n,attempts,seed):
    """Connected tree-first family. Vary excess edges and symbol distribution."""
    rng=random.Random(seed);seen=set()
    for t in range(attempts):
        style=t%4
        pool=(('gamma','delta'),('gamma','delta','epsilon'),('gamma','gamma','delta','epsilon'),('gamma','delta','delta','epsilon'))[style]
        kinds=['gamma','delta']+[rng.choice(pool) for _ in range(n-2)]
        u=init(kinds,[((1,0),(2,0))]);avail=[(a,p) for a in (1,2) for p in (1,2)]
        order=list(range(3,n+1));rng.shuffle(order)
        for a in order:
            if not avail:break
            x=rng.choice(avail);avail.remove(x);ps=list(range(ARITY[u.agents[a]]+1));p=rng.choice(ps);ps.remove(p);u.connect(x,(a,p));avail.extend((a,p) for p in ps)
        else:
            rng.shuffle(avail);extra=rng.randrange(len(avail)//2+1) if t%3 else len(avail)//2
            for a,b in zip(avail[:2*extra:2],avail[1:2*extra:2]):u.connect(a,b)
            key=canon(u)
            if key not in seen:seen.add(key);yield u,dict(family='tree_first',n=n,style=style,excess=extra,attempt=t)

def mutate(attempts=1800,seed=97097):
    """Alter recurrence entries using two-wire switches, retyping or opening wires."""
    rng=random.Random(seed);seen=set();bases=[];bk=set()
    for r in load('g095_cycle_growth.json'):
        u=Universe.from_state(r['initial']);k=canon(u)
        if k not in bk:bk.add(k);bases.append(u)
    for t in range(attempts):
        u=rng.choice(bases);kinds=[u.agents[a] for a in sorted(u.agents)];mp={a:i+1 for i,a in enumerate(sorted(u.agents))}
        es=[((mp[a[0]],a[1]),(mp[b[0]],b[1])) for a,b in u.wires.items() if a<b]
        mode=t%4
        if mode==0:
            if len(es)<2:continue
            i,j=rng.sample(range(len(es)),2);a,b=es[i];c,d=es[j]
            if rng.randrange(2):c,d=d,c
            es[i]=(a,c);es[j]=(b,d)
        elif mode==1:
            if not es:continue
            es.pop(rng.randrange(len(es)))
        elif mode==2:
            i=rng.randrange(len(kinds))
            if kinds[i]=='epsilon':continue
            kinds[i]='gamma' if kinds[i]=='delta' else 'delta'
        else:
            if len(es)<2:continue
            for i in sorted(rng.sample(range(len(es)),2),reverse=True):es.pop(i)
        v=init(kinds,es)
        if not v.active_pairs() or len(rooted(v,1)[1])!=len(kinds):continue
        key=canon(v)
        if key in seen:continue
        seen.add(key);yield v,dict(family='mutated_recurrence',n=len(kinds),style=mode,attempt=t)

def audit(initial,bound=24,limit=180):
    """BFS, check all successors unless explicit negative witness or budget.
    Finite positive closure includes every native edge, all states active.
    """
    u=Universe.from_state(initial);u.capacity=bound+2;u.fuel=1000000
    states=[u.state()];keys={canon(u):0};parent=[None];edges=[];peak=len(u.agents);ntrans=0
    def result(status,i,pump=None,cycle=None):
        ps=[];j=i
        while parent[j] is not None:j,p=parent[j];ps.append(p)
        out=dict(status=status,states=len(states),expanded=len(edges),transitions=ntrans,peak=peak,prefix=list(reversed(ps)),terminal=states[i])
        if pump:out.update(pump_index=pump[0],mapping=pump[1])
        if cycle:out.update(cycle=cycle)
        return out
    i=0
    while i<len(states):
        v=Universe.from_state(states[i])
        if not v.active_pairs():return result('quiescent',i)
        cy=directed_cycle(v)
        if cy:return result('directed_growth',i,cycle=cy)
        pp=find_pump(v)
        if pp:return result('embedded_growth',i,pump=pp)
        if i>=limit:return result('node_bound',i)
        row=[]
        for p in v.active_pairs():
            w=Universe.from_state(v.state());w.rewrite(*p);ntrans+=1;peak=max(peak,len(w.agents));h=canon(w)
            if h not in keys:keys[h]=len(states);states.append(w.state());parent.append((i,p))
            j=keys[h];row.append(j)
            if len(w.agents)>bound:return result('overflow',j)
        edges.append(row);i+=1
    rev=[[] for _ in states]
    for i,row in enumerate(edges):
        for j in row:rev[j].append(i)
    back={0};todo=[0]
    while todo:
        for k in rev[todo.pop()]:
            if k not in back:back.add(k);todo.append(k)
    return dict(status='closed_recurrent' if len(back)==len(states) else 'closed_nonquiescent',states=len(states),expanded=len(edges),transitions=ntrans,peak=peak,returnable=len(back),graph=edges,quotient_states=states)

def run(gen,bound=24,limit=180):
    rows=[];counts=Counter();totals=Counter()
    for u,meta in gen:
        a=audit(u.state(),bound,limit);counts[a['status']]+=1;totals.update({k:a[k] for k in ('states','expanded','transitions')});rows.append(dict(meta=meta,initial=u.state(),**a))
    return dict(bound=bound,limit=limit,counts=dict(counts),totals=dict(totals),rows=rows)

def save(f,d):
    (ROOT/f).write_text(json.dumps(d,separators=(',',':'))+'\n');print(f,d['counts'],d.get('totals'),flush=True)

if __name__=='__main__':
    import sys
    mode=sys.argv[1]
    if mode=='mutate':save('g097_mutation.json',run(mutate(int(sys.argv[2]))))
    else:
        n=int(mode);save(f'g097_tree_{n}.json',run(generate(n,int(sys.argv[2]),97000+n)))
