"""Broader closed net sampling; exact recurrence not assumed to be feedback."""
from g094_recycling import build
from g094_graph import work_patterns,graph
from g064_recurrence import canon,rooted,mapping,verify_mapping
from genesis_kernel import Universe
from collections import Counter
import random,json

def sample(n,count,seed):
    rng=random.Random(seed);seen=set()
    for _ in range(count):
        ports=[(a,p) for a in range(1,n+1) for p in range(3) if (a,p) not in ((1,0),(2,0))];rng.shuffle(ports)
        kinds=('gamma','delta')+tuple(rng.choice(('gamma','delta')) for _ in range(n-2))
        u=build(kinds,(((1,0),(2,0)),)+tuple(zip(ports[::2],ports[1::2])))
        if len(rooted(u,1)[1])!=n:continue
        k=canon(u)
        if k in seen:continue
        seen.add(k);yield u

def cycle(u,steps=40,cap=24):
    h={canon(u):0};states=[u.state()];pairs=[]
    for _ in range(steps):
        ps=u.active_pairs()
        if not ps:return 'quiescent',None
        p=min(ps,key=lambda p:(u.agents[p[0]]!=u.agents[p[1]],p))
        if u.agents[p[0]]!=u.agents[p[1]] and len(u.agents)+2>cap:return 'population_bound',None
        u.rewrite(*p);pairs.append(p);k=canon(u)
        if k in h:
            i=h[k];a=Universe.from_state(states[i]);m=mapping(a,u)
            if m is None:return 'disconnected_cycle',None
            assert verify_mapping(a,u,m)
            motif=any(work_patterns(Universe.from_state(s)) for s in states[i:]);replaced=not(set(a.agents)&set(u.agents))
            return 'cycle',dict(entry=states[i],terminal=u.state(),pairs=pairs[i:],entry_step=i,mapping=m,full_replacement=replaced,work_motif=motif)
        h[k]=len(pairs);states.append(u.state())
    return 'step_bound',None

def experiment():
    out=[];cycles={}
    for n,num in ((4,1500),(6,2000),(8,2000),(10,1000)):
        c=Counter();w=[]
        for u in sample(n,num,9400+n):
            c['unique']+=1;status,r=cycle(u);c[status]+=1
            if r:
                c['full_replacement']+=r['full_replacement'];c['motif']+=r['work_motif']
                k=canon(Universe.from_state(r['entry']))
                if k not in cycles:cycles[k]=r;w.append(r)
        out.append(dict(n=n,attempts=num,seed=9400+n,counts=dict(c),new_cycle_entries=len(w)));print(out[-1],flush=True)
    # Canonical finite reachability for distinct entry graphs (bounded sample if needed).
    audits=[];entries=list(cycles.values());print('entries',len(entries),flush=True)
    for r in entries:
        cap=max(12,len(r['entry']['agents'])+4)
        audits.append(graph(r['entry'],cap,limit=600))
    return dict(sampling=out,cycle_entries=entries,graph_audits=audits)
if __name__=='__main__':
    d=experiment();open('g094_general.json','w').write(json.dumps(d,indent=2)+'\n')
    print('graphs',len(d['graph_audits']), 'safe',sum(g.get('complete') and not g.get('blocked_choices') and not g.get('quiescent') and not g.get('nonreturnable_states') for g in d['graph_audits']))
