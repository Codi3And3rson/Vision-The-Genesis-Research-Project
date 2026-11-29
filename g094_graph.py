"""Exact finite canonical reachability of closed recurrent seed graphs.
Capacity is a host constraint; blocked transitions are recorded, never treated as native rules.
"""
from genesis_kernel import Universe
from g064_recurrence import canon,rooted,mapping,verify_mapping,native_step
from collections import deque,Counter
import json

def work_patterns(u):
    """G093 local C/R/W/S motif; may coexist with other active pairs."""
    out=[]
    for r in u.agents:
        if u.agents[r]!='gamma' or u.wires.get((r,1))!=(r,2):continue
        wp=u.wires.get((r,0))
        if not wp or wp[1]!=0 or u.agents[wp[0]]!='gamma':continue
        w=wp[0]
        for i,j in ((1,2),(2,1)):
            c=u.wires.get((w,i));s=u.wires.get((w,j))
            if c and s and c[1]==s[1]==0 and u.agents[c[0]]=='gamma' and u.agents[s[0]]=='delta' and u.wires.get((c[0],1))==(c[0],2):out.append((c[0],r,w,s[0]))
    return out

def graph(initial,capacity,limit=20000):
    u=Universe.from_state(initial);u.capacity=capacity;u.fuel=1000000
    states=[u.state()];keys={canon(u):0};edges=[];blocked=[];halt=[];motifs=[];i=0
    while i<len(states) and len(states)<=limit:
        u=Universe.from_state(states[i]);ps=u.active_pairs();out=[];b=[]
        if not ps:halt.append(i)
        if work_patterns(u):motifs.append(i)
        for p in ps:
            if u.agents[p[0]]!=u.agents[p[1]] and len(u.agents)+2>capacity:b.append(p);continue
            v=Universe.from_state(u.state());v.rewrite(*p);k=canon(v)
            if k not in keys:keys[k]=len(states);states.append(v.state())
            out.append((keys[k],p))
        edges.append(out);blocked.append(b);i+=1
    complete=i==len(states)
    if not complete:return dict(capacity=capacity,complete=False,states=len(states),expanded=i,motifs=len(motifs))
    # reverse reachability to starting topology: all states that can recover.
    rev=[[] for _ in states]
    for x,row in enumerate(edges):
        for y,p in row:rev[y].append(x)
    back={0};todo=[0]
    while todo:
        for x in rev[todo.pop()]:
            if x not in back:back.add(x);todo.append(x)
    stuck=[j for j,row in enumerate(edges) if not row and blocked[j]]
    # Every canonical node reachable by construction; back is SCC of initial state.
    return dict(capacity=capacity,complete=True,states=len(states),transitions=sum(map(len,edges)),blocked_choices=sum(map(len,blocked)),blocked_states=sum(bool(b) for b in blocked),capacity_deadlocks=len(stuck),quiescent=len(halt),returnable_states=len(back),nonreturnable_states=len(states)-len(back),motif_states=len(motifs),motif_returnable=sum(x in back for x in motifs),population_hist=dict(Counter(len(s['agents']) for s in states)),initial=states[0],examples=dict(motif=states[motifs[0]] if motifs else None,blocked=states[stuck[0]] if stuck else None,nonreturnable=next((s for j,s in enumerate(states) if j not in back),None)))

if __name__=='__main__':
    old=json.load(open('g064_results.json'));out=[]
    for i,w in enumerate(old['witnesses']):
        for cap in (8,10,12,14,16):
            r=graph(w['initial'],cap);out.append(dict(witness=i+1,**r));print(i+1,cap,{k:v for k,v in r.items() if k not in ('initial','examples','population_hist')},flush=True)
    open('g094_graph.json','w').write(json.dumps(out,indent=2)+'\n')
