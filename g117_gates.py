"""Causal activation and principal-wire gate synthesis; native kernel unchanged."""
from g116_policy import *

def unlink(u,p):
    q=u.wires.pop(p);del u.wires[q];return q

def insert_gate(u,p,kind):
    v=clone(u);a,b=p;assert unlink(v,(a,0))==(b,0)
    x,y=v.new_agent(kind),v.new_agent(kind);j=2 if kind=='gamma' else 1
    v.connect((x,0),(y,0));v.connect((a,0),(x,1));v.connect((b,0),(y,j));v.connect((x,2),(y,3-j));v.validate()
    return v,(x,y)

def audit():
    c=Counter();examples={}
    for fam in read('g116_envelope.json')['rows']:
        for st in fam['result']['states']:
            u=clone(st);ps=u.active_pairs();c['states']+=1
            for p in ps:
                v=clone(u);v.rewrite(*p);c['native_options']+=1
                others=set(ps)-{p};assert others<=set(v.active_pairs());c['persistent_pair_checks']+=len(others)
                born=set(v.agents)-set(u.agents);new=set(v.active_pairs())-others;c['new_pairs']+=len(new)
                for q in new:
                    if set(q)&born:c['new_with_birth']+=1
                    else:
                        c['new_survivor_pair']+=1;assert all(u.wires[a,0][0] in p for a in q)
                        examples.setdefault('survivor_activation',dict(initial=u.state(),pair=p,new=q,terminal=v.state()))
                for q in others:
                    w=clone(v);w.rewrite(*q);z=clone(u);z.rewrite(*q);z.rewrite(*p)
                    assert correspondence(w,z) is not None;c['ordered_diamond_checks']+=1
    return dict(stats=dict(c),examples=examples)

def serial():
    c=Counter();rows=[]
    u=Universe(capacity=8192,fuel=1000000);a=u.new_agent('gamma');b=u.new_agent('delta');u.connect((a,0),(b,0));u.connect((a,1),(b,1));u.connect((a,2),(b,2));assert mixed_cycle(u)
    bases=[u]+[clone(r['initial']) for r in read('g115_certificates.json')['rows']]
    for i,u in enumerate(bases):
        p=tuple(mixed_pairs(u)[0]);others=set(u.active_pairs())-{p}
        for d in (1,2,4,8,16,32,64):
            for mode in (0,1):
                v=clone(u);gates=[];q=p
                for j in range(d):v,q=insert_gate(v,q,('gamma','delta')[(j+mode)%2]);gates.append(q)
                initial=v.state();assert not passive(v)[0];c['chains']+=1;c['inserted_agents']+=2*d
                for j in reversed(range(d)):
                    assert set(v.active_pairs())==others|{gates[j]};assert p not in v.active_pairs();v.rewrite(*gates[j]);assert not passive(v)[0];c['gate_rewrites']+=1
                assert v.agents==u.agents and v.wires==u.wires;assert p in v.active_pairs();assert mixed_cycle(v);c['exact_releases']+=1
                cy=mixed_cycle(v);n=len(v.agents)
                for _ in range(8):cy,_=cycle_step(v,cy);c['growth_rewrites']+=1
                assert len(v.agents)==n+16
                rows.append(dict(family=i,depth=d,mode=mode,initial=initial,gates=gates,target=p,release=u.state(),growth_terminal=v.state()))
    return dict(stats=dict(c),rows=rows)

def deferrals(u):
    for a,b in mixed_pairs(u):
        for x,y in sorted((x,y) for x,y in u.wires.items() if x<y and x[1] and y[1]):
            for X,Y in ((x,y),(y,x)):
                v=clone(u);unlink(v,(a,0));unlink(v,x);v.connect((a,0),X);v.connect((b,0),Y);v.validate()
                yield v,dict(pair=(a,b),aux=(X,Y))

def classify(v):
    p=path(v,steps=128,bound=128);w=clone(v);n=0
    for pair,wt,rule in p['trace']:
        assert w.rewrite(*pair)==rule;n+=wt;z,f,_=core_forest(w);assert len(f)==n
    z,f,_=core_forest(w);assert canon(z)==canon(clone(p['terminal']))
    extra=[]
    if p['status']=='flow_growth':
        cy=mixed_cycle(w);assert cy;pop=len(w.agents)
        for _ in range(8):cy,q=cycle_step(w,cy);extra.append(q)
        assert len(w.agents)==pop+16
    if p['status']=='terminal':assert not w.active_pairs()
    return p,extra,w.state()

def screen():
    c=Counter();rows=[];seen=set();hist=Counter()
    starts=[(i,j,clone(e['initial'])) for i,r in enumerate(read('g115_certificates.json')['rows']) for j,e in enumerate(r['period'])]
    for i,j,u in starts:
        for v,edit in deferrals(u):
            c['raw']+=1
            if passive(v)[0]:c['initial_passive']+=1;continue
            k=canon(v)
            if len(k)!=1:c['disconnected']+=1;continue
            if k in seen:c['duplicate']+=1;continue
            seen.add(k);c['connected_zero_passive']+=1;assert len(v.active_pairs())==len(u.active_pairs())-1
            releases=[];target=tuple(edit['pair']);c['immediate_growth']+=bool(mixed_cycle(v))
            for q in v.active_pairs():
                w=clone(v);w.rewrite(*q);c['release_trials']+=1
                if target in w.active_pairs():
                    releases.append(q);c['release_options']+=1
                    z=clone(u);z.rewrite(*q);c['exact_release_to_original_successor']+=correspondence(w,z) is not None
            c['releasing_roots']+=bool(releases)
            p,extra,terminal=classify(v);c[p['status']]+=1;c['classification_rewrites']+=len(p['trace']);c['growth_rewrites']+=len(extra);hist[(bool(releases),p['status'])]+=1
            rows.append(dict(family=i,phase=j,edit=edit,initial=v.state(),release_options=releases,classification=p,growth_steps=extra,terminal=terminal))
        print('phase',i,j,dict(c),flush=True)
    return dict(stats=dict(c),hist=[dict(releases=a,status=b,count=n) for (a,b),n in sorted(hist.items())],rows=rows)

if __name__=='__main__':
    import sys
    mode=sys.argv[1];r=globals()[mode]();write('g117_'+mode+'.json',r);print(mode,r['stats'],flush=True)
