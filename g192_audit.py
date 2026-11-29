"""Independent certificate replay and species-ledger lower bound."""
from g192_research import *
from collections import deque
RULE_VECTORS=((1,1,0),(-2,0,0),(0,-2,0),(0,0,-2),(-1,0,1),(0,-1,1))

def ledger_table(depth):
    dist={(0,0,0):0};q=deque([(0,0,0)])
    while q:
        x=q.popleft();d=dist[x]
        if d==depth:continue
        for v in RULE_VECTORS:
            y=tuple(a+b for a,b in zip(x,v))
            if y not in dist:dist[y]=d+1;q.append(y)
    return dist

def species(u):
    c=Counter(u.agents.values());return tuple(c[x] for x in ('gamma','delta','epsilon'))

def diff(a,b):return tuple(y-x for x,y in zip(species(a),species(b)))

def replay(r):
    u=ready(r['initial']);# Some probe initial states have reset fuel already; use stored actual state.
    u=Universe.from_state(r['initial'])
    for p in r['trace']:u.rewrite(*p)
    assert u.state()==r['final'];return u

def audit(z):
    ws=read('g064_results.json')['witnesses'];Ds=[ready(w['initial']) for w in ws];stats=Counter();table=ledger_table(14);cases=[]
    for label,rs,T in [(f'daughter:{i}',rs,Ds[i]) for i,rs in enumerate(z['daughter_repairs'])]+[(r['label'],rs,ready(r['initial'])) for r,rs in zip(z['rows'],z['parent_repairs'])]:
        seen=set()
        for r in rs:
            A=ready(r['initial']);k=canon(A);assert k not in seen;seen.add(k);u=replay(r);assert canon(u)==canon(T);stats['repair_certificates']+=1;stats['repair_steps']+=len(r['trace']);d=diff(A,T);lb=table[d];pop=abs(sum(d))//2;assert pop<=lb<=len(r['trace']);stats['ledger_stronger']+=int(lb>pop);stats['ledger_exact']+=int(lb==len(r['trace']));stats['ledger_gap_sum']+=lb-pop
        # Independently forward search a stratified small sample of repairs.
        for r in rs[::max(1,len(rs)//3)][:3]:
            A=ready(r['initial']);depth=len(r['trace']);f=exact_branch(A,T,depth,128);stats['forward_audits']+=1;stats['forward_trials']+=f['stats'].get('trials',0)
            if f['trace'] is not None:
                v=ready(A.state());
                for p in f['trace']:v.rewrite(*p)
                assert canon(v)==canon(T);stats['forward_recovered']+=1
            else:assert not f['complete'];stats['forward_capped']+=1
    for r in z['probes']:
        # Probe starts with ready(P.state()) so fuel equals stored initial fuel.
        replay(r);stats['probe_certificates']+=1;stats['probe_steps']+=len(r['trace'])
    for s,t in z['extinction_certificates']:
        u=Universe.from_state(s)
        for p in t:u.rewrite(*p)
        assert not u.agents;stats['extinction_certificates']+=1;stats['extinction_steps']+=len(t)
    for r in z['controls']:
        u=Universe.from_state(r['initial']);D=Ds[r['daughter']]
        for i,p in enumerate(r['trace'],1):
            u.rewrite(*p)
            if i==r['construction']:assert u.state()==r['boundary'] and canon(u)==tuple(sorted(canon(D)+canon(D)))
        assert u.state()==r['final'] and canon(u)==tuple(sorted(canon(D)+canon(D)));stats['controls']+=1;stats['control_steps']+=len(r['trace']);stats['recurrence_cycles']+=16
    # Compare count-only bounds on all selected parent->parent+daughter targets.
    for r in z['rows']:
        P=ready(r['initial'])
        for D in Ds:
            delta=species(D);cases.append(dict(label=r['label'],daughter=list(delta),population_lb=sum(delta)//2,ledger_lb=table[delta]))
    return dict(stats=dict(stats),ledger_vectors=len(table),target_bounds=cases)
if __name__=='__main__':
    z=audit(read('g192_evidence.json'));open('g192_audit.json','w').write(json.dumps(z,separators=(',',':'))+'\n');print(json.dumps(z['stats'],indent=2))
