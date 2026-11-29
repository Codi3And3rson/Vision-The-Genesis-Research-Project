"""Exact anchor-labelled reachability; distinguish genuine register state from symmetry."""
import json
from pathlib import Path
from collections import Counter
from genesis_kernel import Universe, ARITY
from g064_recurrence import canon, native_step

def labelled(u,anchors):
    tags={a:i+1 for i,a in enumerate(anchors)}
    def rooted(r):
        ids={r:0};order=[r];rows=[]
        for a in order:
            row=[(u.agents[a],tags.get(a,0))]
            for p in range(ARITY[u.agents[a]]+1):
                b=u.wires.get((a,p))
                if not b:row.append((-1,-1));continue
                if b[0] not in ids:ids[b[0]]=len(order);order.append(b[0])
                row.append((ids[b[0]],b[1]))
            rows.append(tuple(row))
        return tuple(rows),order
    unseen=set(u.agents);parts=[]
    while unseen:
        _,o=rooted(min(unseen));unseen.difference_update(o);parts.append(min(rooted(x)[0] for x in o))
    return tuple(sorted(parts))

def graph(initial,anchors,bound,limit=2000):
    u=Universe.from_state(initial);u.capacity=bound+2;u.fuel=100000;start=u.state();base=canon(u);key=labelled(u,anchors);states=[start];ids={key:0};parents=[None];counts=Counter();examples={};i=0
    while i<len(states) and i<limit:
        v=Universe.from_state(states[i]);assert all(a in v.agents for a in anchors)
        if canon(v)==base and labelled(v,anchors)!=key:
            counts['register_update']+=1
            if 'update' not in examples:
                j=i;ps=[]
                while parents[j] is not None:j,p=parents[j];ps.append(p)
                z=Universe.from_state(start);log=[native_step(z,p) for p in reversed(ps)];examples['update']=dict(trace=log,terminal=z.state())
        for p in v.active_pairs():
            if set(p)&set(anchors):raise AssertionError('anchor unexpectedly active')
            w=Universe.from_state(v.state());w.rewrite(*p)
            if len(w.agents)>bound:counts['overflow_choices']+=1;continue
            counts['transitions']+=1;k=labelled(w,anchors)
            if k not in ids:ids[k]=len(states);states.append(w.state());parents.append((i,p))
        i+=1
    return dict(initial=start,anchors=anchors,bound=bound,complete=i==len(states),states=len(states),expanded=i,counts=dict(counts),examples=examples)

def experiment():
    d=json.loads(Path('g095_transport.json').read_text());rows=[]
    for i,r in enumerate(d['fixed_returns']):rows.append(dict(entry=r['entry'],cuts=r['cuts'],**graph(r['initial'],r['anchors'],max(16,r['peak']))))
    for i,r in enumerate(json.loads(Path('g094_register.json').read_text())['witnesses']):rows.append(dict(inherited=i,**graph(r['initial'],r['anchors'],16)))
    return rows
if __name__=='__main__':
    r=experiment();print([(x['states'],x['complete'],x['counts']) for x in r]);open('g095_register.json','w').write(json.dumps(r,indent=2)+'\n')
