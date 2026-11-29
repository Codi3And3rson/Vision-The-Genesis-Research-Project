from genesis_kernel import Universe, ARITY
from itertools import product
from collections import Counter

def rooted(u,root):
    order=[root]; labels={root:0}; rows=[]
    for a in order:
        row=[u.agents[a]]
        for p in range(ARITY[u.agents[a]]+1):
            b=u.wires.get((a,p))
            if b is None:row.append((-1,-1));continue
            if b[0] not in labels:labels[b[0]]=len(order);order.append(b[0])
            row.append((labels[b[0]],b[1]))
        rows.append(tuple(row))
    return tuple(rows),order

def canon(u):
    unseen=set(u.agents); parts=[]
    while unseen:
        _,order=rooted(u,min(unseen));unseen.difference_update(order)
        parts.append(min(rooted(u,r)[0] for r in order))
    return tuple(sorted(parts))

def matchings(ports,partial):
    if not ports:yield ();return
    a,*rest=ports
    if partial:yield from matchings(rest,partial)
    for i,b in enumerate(rest):
        for tail in matchings(rest[:i]+rest[i+1:],partial):yield ((a,b),)+tail

def worlds(n,partial):
    for tail in product(('gamma','delta'),repeat=n-2):
        kinds=('gamma','delta')+tail
        ports=[(a,p) for a in range(1,n+1) for p in range(3) if (a,p) not in ((1,0),(2,0))]
        for edges in matchings(ports,partial):
            u=Universe(capacity=32,fuel=32)
            for k in kinds:u.new_agent(k)
            u.connect((1,0),(2,0))
            for a,b in edges:u.connect(a,b)
            if len(rooted(u,1)[1])==n:yield u


import json,random
from pathlib import Path
from genesis_kernel import digest
ROOT=Path(__file__).resolve().parent

def mapping(a,b):
    """Explicit port- and symbol-preserving bijection for connected graphs."""
    if len(a.agents)!=len(b.agents) or not a.agents:return None
    code,ao=rooted(a,min(a.agents))
    if len(ao)!=len(a.agents):return None
    for r in b.agents:
        bc,bo=rooted(b,r)
        if bc==code:
            m=dict(zip(ao,bo));assert verify_mapping(a,b,m);return m
    return None

def verify_mapping(a,b,m):
    return (set(m)==set(a.agents) and set(m.values())==set(b.agents)
            and len(m)==len(set(m.values()))
            and all(a.agents[x]==b.agents[y] for x,y in m.items())
            and {((m[x],p),(m[y],q)) for (x,p),(y,q) in a.wires.items()}==set(b.wires.items()))

def native_step(u,p):
    old=set(u.agents);start=u.next_id;before=digest(u.state());rule=u.rewrite(*p)
    return dict(pair=list(p),rule=rule,consumed=sorted(old-set(u.agents)),born=list(range(start,u.next_id)),agents=len(u.agents),wires=len(u.wires)//2,before=before,after=digest(u.state()))

def screen():
    summaries=[];witnesses=[]
    for n,partial in [(2,True),(3,True),(4,False)]:
        c=Counter();seen=set()
        for u in worlds(n,partial):
            c['raw']+=1;key=canon(u)
            if key in seen:continue
            seen.add(key);c['unique']+=1
            hist={key:0};initial=u.state();log=[]
            for step in range(24):
                ps=u.active_pairs()
                if not ps:c['quiescent']+=1;break
                if len(u.agents)>20:c['size_bound']+=1;break
                p=ps[0];u.rewrite(*p);log.append(list(p));k=canon(u)
                if k in hist:
                    c['cycle']+=1
                    if hist[k]==0:
                        c['initial_recurrence']+=1
                        witnesses.append(dict(initial=initial,pairs=log,terminal=u.state(),mapping=mapping(Universe.from_state(initial),u)))
                    break
                hist[k]=step+1
            else:c['step_bound']+=1
        summaries.append(dict(n=n,partial=partial,**{k:c[k] for k in ('raw','unique','quiescent','size_bound','step_bound','cycle','initial_recurrence')}))
    return summaries,witnesses

def four_step(initial,cut=None):
    a=Universe.from_state(initial)
    if cut is not None:
        x,y=map(tuple,initial['wires'][cut]);del a.wires[x];del a.wires[y];a.validate()
    # Compare even cut experiments to the uncut target; no graph edits after initialization.
    target=Universe.from_state(initial);counts=Counter();examples={};nodes=0
    def visit(u,log):
        nonlocal nodes
        nodes+=1
        if len(log)==4 or not u.active_pairs():
            m=mapping(target,u)
            ok=m is not None and not(set(a.agents)&set(u.agents)) and len(log)==4
            label='restored' if ok else 'quiescent_early' if len(log)<4 else f'not_restored_{len(u.agents)}_agents'
            counts[label]+=1
            examples.setdefault(label,dict(trace=log,terminal=u.state(),mapping=m))
            return
        for p in u.active_pairs():
            v=Universe.from_state(u.state());ev=native_step(v,p);visit(v,log+[ev])
    visit(a,[])
    return dict(cut=cut,initial=a.state(),nodes=nodes,counts=dict(counts),examples=examples)

def long_run(initial,cycles=256):
    u=Universe.from_state(initial);u.fuel=4*cycles;u.capacity=8
    start=u.state();template=Universe.from_state(start);records=[];peak=len(u.agents);rules=Counter();births=0;consumed=0
    for i in range(cycles):
        before=Universe.from_state(u.state());trace=[]
        for _ in range(4):
            ev=native_step(u,u.active_pairs()[0]);trace.append(ev);rules[ev['rule']]+=1;births+=len(ev['born']);consumed+=len(ev['consumed']);peak=max(peak,len(u.agents))
        m=mapping(before,u);assert m and verify_mapping(template,u,mapping(template,u)) and not(set(before.agents)&set(u.agents))
        records.append(dict(cycle=i+1,mapping=m,trace=trace))
    return dict(initial=start,terminal=u.state(),cycles=cycles,peak_agents=peak,rules=dict(rules),births=births,consumed=consumed,records=records)

def scaffold_audit():
    from g063_inheritance import audit
    result=audit(8);a=Universe.from_state(result['initial']);e=result['examples']['success'];b=Universe.from_state(e['state']);v=Universe.from_state(a.state())
    rules=Counter();births=consumed=0
    for item in e['log']:
        ev=native_step(v,item['pair']);assert ev['after']==item['hash'];rules[ev['rule']]+=1;births+=len(ev['born']);consumed+=len(ev['consumed'])
    assert v.state()==b.state()
    r=result['roles'];final_receiver=next(x for x in b.agents if x>=a.next_id)
    assert len([x for x in b.agents if x>=a.next_id])==1
    return dict(generations=8,initial_agents=len(a.agents),initial_wires=len(a.wires)//2,terminal_agents=len(b.agents),terminal_wires=len(b.wires)//2,initial_survivors=len(set(a.agents)&set(b.agents)),native_born_survivors=1,initial_cleaners=list(r['cleaners'][0]),terminal_cleaners=list(r['cleaners'][-1]),terminal_cleaner_auxiliaries=[[b.wires.get((x,k)) for k in (1,2)] for x in r['cleaners'][-1]],terminal_receiver=final_receiver,terminal_active_pairs=b.active_pairs(),rules=dict(rules),births=births,consumed=consumed,initial=a.state(),terminal=b.state(),graph_isomorphic=canon(a)==canon(b))

def experiment():
    summaries,witnesses=screen();assert len(witnesses)==2
    for w in witnesses:
        w['four_step_audit']=four_step(w['initial']);w['wire_deletions']=[four_step(w['initial'],i) for i in range(len(w['initial']['wires']))];w['long_run']=long_run(w['initial'])
    return dict(objective='G-064',scope='Connected gamma/delta nets, designated 1-2 gamma-delta active pair, 2-3 agents partial matchings and 4 agents perfect matchings; minimum-ID schedule on first enumerated labeled representative; up to 24 rewrites and pre-step size threshold 20, capacity 32; exact shape ignores ID, fuel, tick, next_id.',screen=summaries,witnesses=witnesses,scaffold=scaffold_audit(),runtime_host_graph_edits=0)
if __name__=='__main__':
    d=experiment();(ROOT/'g064_results.json').write_text(json.dumps(d,indent=2)+'\n')
    print(d['screen'])
    for i,w in enumerate(d['witnesses']):
        print('witness',i+1,'four-step',w['four_step_audit']['counts'],'cuts',dict(sum((Counter(x['counts']) for x in w['wire_deletions']),Counter())), 'cycles',w['long_run']['cycles'],'peak',w['long_run']['peak_agents'],'births',w['long_run']['births'],'consumed',w['long_run']['consumed'])
    print('scaffold',{k:v for k,v in d['scaffold'].items() if k not in ('initial','terminal')})
