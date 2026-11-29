"""Direct serial delta handoff control; deliberately lacks a causal barrier."""
from g081_handoff import *
from genesis_kernel import digest

def world(n):
    u=Universe(capacity=4*n+8,fuel=3*n+2);core=u.new_agent('delta');u.connect((core,1),(core,2));stages=[]
    for _ in range(n):
        t=u.new_agent('gamma');c=u.new_agent('delta');u.connect((c,1),(c,2));u.connect((t,1),(c,0));stages.append((t,c))
    u.connect((core,0),(stages[0][0],0))
    for (t,c),(nt,nc) in zip(stages,stages[1:]):u.connect((t,2),(nt,0))
    return u,stages

def audit_chain(n,limit=20000,literal=False):
    u,stages=world(n);initial=u.state();floor=u.next_id;target=induced(u,[1]);memo={};states=0;peak=len(u.agents);examples={}
    def visit(v,events,early,trace):
        nonlocal states,peak
        ev=dict(events);key=(tuple(sorted(v.agents.items())),tuple(sorted(v.wires.items())),v.next_id,v.tick,v.fuel,events,early)
        if not literal and key in memo:return memo[key]
        if states>=limit:return Counter(node_bound=1)
        states+=1;peak=max(peak,len(v.agents));pairs=v.active_pairs();early=set(early)
        for i,(t,c) in enumerate(stages):
            for p in pairs:
                if t in p:
                    a=next(x for x in p if x!=t);expected=1 if i==0 else ev.get(i-1,-100)+1
                    if not (a==expected and v.agents[a]=='delta' and v.wires.get((a,1))==(a,2) and (not i or stages[i-1][1] not in v.agents and not {ev.get(i-1,-100)+j for j in (0,2,3)}&v.agents.keys())):early.add(i)
        if not pairs:
            a=ev.get(n-1,-100)+1;good=len(ev)==n and a>=floor and set(v.agents)=={a} and verify_mapping(target,induced(v,[a]),{1:a}) and (a,0) not in v.wires
            label=('terminal_only' if early else 'strict') if good else 'terminal_reject';out=Counter({label:1});examples.setdefault(label,dict(trace=trace,terminal=v.state(),events=ev,early=sorted(early)))
        elif not v.fuel:out=Counter(fuel_bound=1)
        else:
            out=Counter()
            for p in pairs:
                e=dict(ev)
                if {v.agents[x] for x in p}=={'gamma','delta'}:
                    for i,(t,c) in enumerate(stages):
                        if t in p:e[i]=v.next_id
                    if len(v.agents)+2>v.capacity:out['capacity_bound']+=1;continue
                w=clone(v);step=native_step(w,p);out.update(visit(w,tuple(sorted(e.items())),tuple(sorted(early)),trace+[step]))
        if not literal:memo[key]=out
        return out
    counts=visit(u,(),(),[]);return dict(n=n,initial=initial,counts=dict(counts),states=states,peak=peak,examples=examples)
if __name__=='__main__':
    for n in (1,2,3,4,5,8):
        a=audit_chain(n,limit=10000);print(n,a['counts'],a['states'],a['peak'],flush=True)
