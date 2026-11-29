"""Exact closure of nonincreasing macro-potential edges; observer restriction only."""
from g109_boundary import *
from g106_macro import read,write
from collections import Counter,deque


def audit(initial,limit=50000):
    nodes={};queue=[];graph={};stats=Counter()
    def add(v):
        k=canon(v)
        if k not in nodes:nodes[k]=v.state();queue.append(k)
        return k
    roots={add(v) for v in initial};stats['roots']=len(roots)
    for k in queue:
        if len(queue)>limit:return dict(status='budget',stats=dict(stats),discovered=len(queue))
        v=clone(nodes[k]);P=len(v.agents)+2*sum(defect(v)[0]);es=[];active=v.active_pairs();stats['states']+=1
        stats['normal_forms']+=not active
        for p in active:
            r=verify(v,p);stats['candidate_edges']+=1
            if r['status']=='flow_growth':stats['growth_excluded']+=1;continue
            if r['delta_potential']>0:stats['increases_excluded']+=1;continue
            w=clone(r['normal']);assert len(w.agents)+2*sum(defect(w)[0])==P+r['delta_potential']
            t=add(w);es.append(t);stats['retained_edges']+=1;stats['neutral_edges']+=r['delta_potential']==0
        graph[k]=es;stats['blocked_active']+=bool(active) and not es
    # Topological order, preserving parallel edge multiplicities.
    indeg=Counter({k:0 for k in graph})
    for es in graph.values():indeg.update(es)
    todo=deque(k for k in graph if not indeg[k]);depth={k:0 for k in graph};n=0
    while todo:
        k=todo.popleft();n+=1
        for t in graph[k]:
            depth[t]=max(depth[t],depth[k]+1);indeg[t]-=1
            if not indeg[t]:todo.append(t)
    stats['topologically_removed']=n;stats['max_macro_path']=max(depth.values(),default=0)
    return dict(status='acyclic' if n==len(graph) else 'cycle',stats=dict(stats))


def small():
    roots=[]
    for r in read('g106_small.json')['rows']:
        u=clone(r['initial']);d=direct(u)
        if d and d['status']=='mixed_normal':roots.append(clone(d['terminal']))
    return audit(roots)

def sample():
    roots=[]
    for n in (6,8,12,24):
        rows=read(f'g109_survey_{n}.json')['rows']
        roots.extend(clone(r['normalized']) for r in rows[::max(1,len(rows)//24)])
    return audit(roots,limit=20000)

if __name__=='__main__':
    import sys
    f=sys.argv[1];r=small() if f=='small' else sample();write(f'g109_neutral_{f}.json',r);print(r,flush=True)
