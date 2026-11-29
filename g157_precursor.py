"""Exact inverse precursors for reduced-264 with controlled older-agent survival.
These are finite construction controls, not returning emitters.
"""
from g156_skeleton import *
from g155_birth import Observer
from g143_guard import same

class Partial(Observer):
    def __init__(self,base,groups):
        self.u=Universe(capacity=8192,fuel=1000000);self.shadow=clone(base);self.shadow.capacity=8192;self.shadow.fuel=1000000;self.mods=[];self.labels={};self.helpers={};self.stats=collections.Counter();mp={};used={a for g in groups for a in g}
        assert len(used)==2*len(groups)
        for a,sp in sorted(base.agents.items()):
            if a not in used:
                b=self.u.new_agent(sp);self.labels[b]=a;mp.update({(a,i):(b,i) for i in range(3)})
        for a,b in groups:
            sp=base.agents[a];assert sp==base.agents[b];other='gamma' if sp=='delta' else 'delta';A,B,X,Y=[self.u.new_agent(s) for s in ('gamma','delta',other,other)];self.u.connect((A,0),(B,0))
            if sp=='delta':
                self.u.connect((B,1),(X,0));self.u.connect((B,2),(Y,0));m={(a,0):(A,1),(b,0):(A,2),(a,1):(X,2),(a,2):(Y,2),(b,1):(X,1),(b,2):(Y,1)}
            else:
                self.u.connect((A,1),(X,0));self.u.connect((A,2),(Y,0));m={(a,0):(B,1),(b,0):(B,2),(a,1):(X,1),(a,2):(Y,1),(b,1):(X,2),(b,2):(Y,2)}
            mp.update(m);self.mods.append(dict(target=(a,b),species=sp,source=(A,B),helpers=(X,Y),boundary=list(m.items())))
        for a,b in wires(base):self.u.connect(mp[a],mp[b])
        self.u.validate();self.unstarted=set(range(len(self.mods)))

def run():
    r=load('g136_cores.json')['rows'][2];d=clone(r['min_state']);rng=random.Random(157077);pairings=[]
    def pairs(shuffle):
        q=[]
        for sp in ('gamma','delta'):
            a=sorted(x for x in d.agents if d.agents[x]==sp)
            if shuffle:rng.shuffle(a)
            q.extend(zip(a[::2],a[1::2]))
        return q
    fixed=pairs(False)
    pairings.extend([g for i,g in enumerate(fixed) if mask>>i&1] for mask in range(64))
    for j in range(96):pairings.append(rng.sample(pairs(True),j%7))
    rows=[];stats=collections.Counter()
    for g in pairings:
        o=Partial(d,g);root=o.u.state();old=set(o.labels);initial=set(o.u.agents);trace=[];peak=len(initial);assert len(components(o.u))==1;o.check()
        while o.special():
            p=rng.choice(sorted(o.special()&set(o.u.active_pairs())));o.step(p);o.check();trace.append(p);peak=max(peak,len(o.u.agents))
        assert set(o.u.agents)&initial==old and same(o.shadow,d);assert len(components(o.u))==1 and len(o.u.agents)==12 and len(trace)==3*len(g)
        # Separate native replay, no projection observer.
        v=clone(root)
        for p in trace:v.rewrite(*p)
        assert v.state()==o.u.state();assert verify_mapping(d,v,{b:a for a,b in o.labels.items()})
        # Continue without scheduling restrictions after the finite construction.
        post=[]
        for i in range(64):
            p=rng.choice(v.active_pairs());v.rewrite(*p);post.append(p);assert 12<=len(v.agents)<=52
        stats['trials']+=1;stats['native_construction_steps']+=len(trace);stats['projection_checks']+=o.stats['projection_checks'];stats['continuation_steps']+=len(post);stats['old_survivors']+=len(old)
        rows.append(dict(groups=g,root=root,trace=trace,final=o.u.state(),mapping={b:a for a,b in o.labels.items()},old=len(old),new=12-len(old),peak=peak,bound=52+4*len(g),continuation=post))
    return dict(stats=dict(stats),rows=rows)
if __name__=='__main__':
    z=run();dump('g157_precursor.json',z);print(z['stats'])
