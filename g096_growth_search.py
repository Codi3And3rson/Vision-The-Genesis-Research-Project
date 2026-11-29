"""Breadth-first native exploration for reachable directed-cycle certificates."""
import json
from collections import Counter
from genesis_kernel import Universe
from g064_recurrence import canon,native_step
from g095_cycle_growth import directed_cycle,round_step

def find(initial,bound=32,limit=250):
    u=Universe.from_state(initial);u.capacity=bound+2;u.fuel=1000000;states=[u.state()];keys={canon(u):0};parents=[None];i=0;overflow=0;transitions=0
    while i<len(states) and i<limit:
        v=Universe.from_state(states[i]);c=directed_cycle(v)
        if c:
            j=i;ps=[]
            while parents[j] is not None:j,p=parents[j];ps.append(p)
            w=Universe.from_state(states[0]);log=[native_step(w,p) for p in reversed(ps)];assert w.state()==v.state()
            # Reverify the actual cycle, using a separately initialized observer clone.
            z=Universe.from_state(v.state());z.capacity=max(bound+2,len(z.agents)+8*len(c));cycle=c
            for _ in range(4):cycle,_=round_step(z,cycle)
            assert len(z.agents)==len(v.agents)+8*len(c)
            return dict(status='growth',states=len(states),expanded=i+1,transitions=transitions,overflow=overflow,initial=states[0],prefix=log,cycle=c,terminal=v.state())
        for p in v.active_pairs():
            w=Universe.from_state(v.state());w.rewrite(*p);transitions+=1
            if len(w.agents)>bound:overflow+=1;continue
            h=canon(w)
            if h not in keys:keys[h]=len(states);states.append(w.state());parents.append((i,p))
        i+=1
    return dict(status='unresolved',states=len(states),expanded=i,transitions=transitions,overflow=overflow,initial=states[0],complete=i==len(states) and overflow==0)

def experiment():
    rows=[]
    for r in json.load(open('g095_cycle_growth.json')):
        if r['status']!='not_found':continue
        rows.append(dict(group=r['group'],index=r['index'],**find(r['initial'])))
    return dict(counts=dict(Counter(r['status'] for r in rows)),rows=rows)
if __name__=='__main__':
    d=experiment();print(d['counts'],sum(r['expanded'] for r in d['rows']),flush=True);json.dump(d,open('g096_growth_search.json','w'),separators=(',',':'))
