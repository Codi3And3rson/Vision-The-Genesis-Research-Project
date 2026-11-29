"""Native event identity, reconvergence, and deletion-only injury tests."""
import json,random,itertools
from collections import Counter
from genesis_kernel import Universe
from g134_demo import reference,mapped
from g106_flow import canon,mixed_cycle,cycle_step
from g135_certify import edges

def clone(u):return Universe.from_state(u.state() if isinstance(u,Universe) else u)
def edge(a,b):return tuple(sorted((a,b)))
class State:
    def __init__(self,initial):self.u=clone(initial);self.token={a:('initial',a) for a in self.u.agents};self.done=set()
    def pair(self,p):return frozenset(self.token[a] for a in p)
    def step(self,p,e):
        n=self.u.next_id;self.u.rewrite(*p)
        for a in p:del self.token[a]
        for i,a in enumerate(range(n,self.u.next_id)):self.token[a]=('birth',*e,i)
        self.done.add(e)
    def graph(self):return ({v:self.u.agents[a] for a,v in self.token.items()},frozenset(edge((self.token[a],i),(self.token[b],j)) for (a,i),(b,j) in self.u.wires.items() if (a,i)<(b,j)))
    def active(self):return {self.pair(p):p for p in self.u.active_pairs()}

def prepared(s,periods=64):
    events,_=reference(s,periods);lookup={frozenset(p):e for e,p in events.items()};assert len(events)==len(lookup);return events,lookup

def reconverge(s,events,lookup):
    rng=random.Random(135001);stats=Counter();rows=[];start=clone(s['witness']['initial']);T=len(s['witness']['trace']);key=canon(start)
    for i in range(96):
        x=State(start);steps=[16,31,64,127,256,384][i%6]
        for j in range(steps):
            opts=x.active();p=rng.choice(list(opts));x.step(opts[p],lookup[p]);assert len(x.u.agents)<=s['maximum_population'];stats['prefix_steps']+=1
        K=max(k for k,j in x.done)+1;pending=[e for e in events if e[0]<K and e not in x.done];before=len(x.u.agents)
        for e in pending:
            p=x.active()[frozenset(events[e])];x.step(p,e);stats['completion_steps']+=1
        # Separate reference replay to exact token-labelled boundary.
        y=State(start)
        for e in events:
            if e[0]>=K:break
            y.step(y.active()[frozenset(events[e])],e)
        assert x.graph()==y.graph() and canon(x.u)==key;stats['exact_boundary_matches']+=1
        rows.append(dict(trial=i,prefix_steps=steps,frontier_population=before,boundary=K,completion=len(pending)))
    return dict(stats=dict(stats),rows=rows)

def distances(s):
    T=len(s['witness']['trace']);D=[[0 if a==b else 10**6 for b in range(T)] for a in range(T)]
    for a,b,d in s['phase_edges']:D[a][b]=min(D[a][b],d)
    for k,a,b in itertools.product(range(T),repeat=3):D[a][b]=min(D[a][b],D[a][k]+D[k][b])
    assert max(map(max,D))<10**6 and [0,0,1] in s['phase_edges'];return D

def perturb(s,events,lookup):
    start=clone(s['witness']['initial']);wires=sorted(edge(a,b) for a,b in start.wires.items() if a<b);D=distances(s);stats=Counter();rows=[];rng=random.Random(135002)
    injuries=[('wire',z) for n in (1,2) for z in itertools.combinations(wires,n)]+[('agent',z) for n in (1,2) for z in itertools.combinations(start.agents,n)]
    for typ,items in injuries:
        x=State(start);y=State(start)
        cuts=list(items) if typ=='wire' else [w for w in wires if any(a[0] in items for a in w)]
        for a,b in cuts:del x.u.wires[a],x.u.wires[b]
        if typ=='agent':
            for a in items:del x.u.agents[a],x.token[a]
        x.u.validate();blocked=None;healed=False;peak=len(x.u.agents)
        for e,ev in events.items():
            p=frozenset(ev);yp=y.active();xp=x.active()
            if p not in xp:blocked=e;break
            x.step(xp[p],e);y.step(yp[p],e);stats['projection_checks']+=1;assert x.u.agents.items()<=y.u.agents.items() and x.u.wires.items()<=y.u.wires.items();peak=max(peak,len(x.u.agents));assert peak<=s['maximum_population']
            if x.graph()==y.graph():healed=True;break
        assert blocked is not None or healed
        if healed:
            rows.append(dict(kind=typ,items=items,status='healed',steps=len(x.done),peak=peak));stats['healed']+=1;continue
        k,j=blocked;caps=[k+D[j][0]+D[0][b] for b in range(len(D))];cap=sum(caps);assert len(x.done)<=cap
        # The omitted occurrence permanently blocks its descendants; phase 0 has a one-period self-edge.
        for trial in range(3):
            # Repeat prefix in a clean copy for each post-injury order.
            xx=State(x.u);yy=State(y.u);xx.token=x.token.copy();yy.token=y.token.copy();xx.done=x.done.copy();yy.done=y.done.copy();xx.u=clone(x.u);yy.u=clone(y.u)
            while xx.u.active_pairs():
                active=xx.active();p=rng.choice(list(active));e=lookup[p];assert e!=blocked and e[0]<caps[e[1]];xx.step(active[p],e);yy.step(yy.active()[p],e);assert xx.u.agents.items()<=yy.u.agents.items() and xx.u.wires.items()<=yy.u.wires.items();stats['projection_checks']+=1;peak=max(peak,len(xx.u.agents));assert len(xx.done)<=cap and peak<=s['maximum_population']
            stats['terminal_replays']+=1
            if trial==0:terminal=canon(xx.u);steps=len(xx.done);pop=len(xx.u.agents)
            else:assert terminal==canon(xx.u) and steps==len(xx.done) and pop==len(xx.u.agents)
        stats['blocked']+=1;rows.append(dict(kind=typ,items=items,status='terminal_certified',blocked=blocked,step_bound=cap,actual_steps=steps,terminal_population=pop,peak=peak))
    return dict(stats=dict(stats),rows=rows)

def run():
    s=json.load(open('g134_seed.json'));events,lookup=prepared(s);a=reconverge(s,events,lookup);print('reconverge',a['stats'],flush=True);json.dump(a,open('g135_identity.json','w'));b=perturb(s,events,lookup);print('injury',b['stats'],flush=True);json.dump(b,open('g135_injury.json','w'))
if __name__=='__main__':run()
