"""G-065: bounded open port graph enumeration and universal first-return audit."""
from collections import Counter
import json
from pathlib import Path
from genesis_kernel import Universe, ARITY, digest
from g064_recurrence import worlds,canon,mapping,native_step,rooted
ROOT=Path(__file__).resolve().parent

def free(u):
    return [(a,p) for a,s in u.agents.items() for p in range(ARITY[s]+1) if (a,p) not in u.wires]

def scan(max_steps=16,max_agents=14):
    seen=set(); counts=Counter(); candidates=[]
    for u in worlds(4,True):
        if not free(u):continue
        counts['raw']+=1; key=canon(u)
        if key in seen:continue
        seen.add(key);counts['unique']+=1
        initial=u.state();hist={key:0};log=[]
        for k in range(max_steps):
            ps=u.active_pairs()
            if not ps:counts['quiescent']+=1;break
            if len(u.agents)>max_agents:counts['population_bound']+=1;break
            p=ps[0];u.rewrite(*p);log.append(p);ck=canon(u)
            if ck in hist:
                counts['cycle']+=1
                if hist[ck]==0:
                    counts['initial_return']+=1
                    a=Universe.from_state(initial)
                    candidates.append(dict(initial=initial,terminal=u.state(),pairs=log,mapping=mapping(a,u),all_originals_replaced=not(set(a.agents)&set(u.agents))))
                break
            hist[ck]=k+1
        else:counts['step_bound']+=1
    return dict(counts=dict(counts),candidates=candidates,max_steps=max_steps,max_agents=max_agents)

def return_audit(initial,depth=8,max_agents=16):
    """Exact labeled-state DAG. Bounds are unresolved, not negative proof."""
    a=Universe.from_state(initial);a.capacity=max_agents;a.fuel=depth
    target=canon(a);orig=set(a.agents);memo={};examples={}
    def visit(u,log):
        key=digest(u.state())
        if key in memo:return memo[key]
        if log and canon(u)==target and not(orig&set(u.agents)):label='full_return'
        elif not u.active_pairs():label='quiescent_without_return'
        elif len(log)==depth:label='depth_bound'
        else:label=None
        if label:
            examples.setdefault(label,dict(trace=log,terminal=u.state(),mapping=mapping(a,u) if label=='full_return' else None));out=Counter({label:1})
        else:
            out=Counter()
            for p in u.active_pairs():
                if {u.agents[x] for x in p}=={'gamma','delta'} and len(u.agents)+2>max_agents:
                    out['capacity_blocked_choice']+=1
                    examples.setdefault('capacity_blocked_choice',dict(trace=log,terminal=u.state(),blocked_pair=list(p)))
                    continue
                v=Universe.from_state(u.state());ev=native_step(v,p);out.update(visit(v,log+[ev]))
        memo[key]=out;return out
    counts=visit(a,[])
    return dict(initial=a.state(),depth=depth,max_agents=max_agents,counts=dict(counts),states=len(memo),examples=examples)


def random_open(n,attempts=4000,seed=6500,max_steps=20,max_agents=18):
    import random
    from g064_recurrence import rooted
    rng=random.Random(seed+n);seen=set();counts=Counter();candidates=[]
    for _ in range(attempts):
        u=Universe(capacity=32,fuel=32)
        for s in ('gamma','delta',*(rng.choice(('gamma','delta','epsilon')) for _ in range(n-2))):u.new_agent(s)
        u.connect((1,0),(2,0));ports=free(u);rng.shuffle(ports)
        # Reserve at least one open port; use even number of remaining endpoints.
        k=rng.randrange(2,len(ports)+1,2) if len(ports)%2 else rng.randrange(2,len(ports),2)
        if k==len(ports):k-=2
        for j in range(0,k,2):u.connect(ports[j],ports[j+1])
        counts['attempts']+=1
        if len(rooted(u,1)[1])!=n:counts['disconnected']+=1;continue
        key=canon(u)
        if key in seen:counts['duplicate']+=1;continue
        seen.add(key);counts['unique']+=1;initial=u.state();history={key:0};states=[initial];pairs=[]
        for j in range(max_steps):
            ps=u.active_pairs()
            if not ps:counts['quiescent']+=1;break
            if len(u.agents)>max_agents:counts['population_bound']+=1;break
            p=ps[0];u.rewrite(*p);pairs.append(p);key=canon(u)
            if key in history:
                counts['cycle']+=1
                entry=Universe.from_state(states[history[key]])
                if entry.agents and free(entry) and len(entry.agents)==len(rooted(entry,min(entry.agents))[1]):
                    counts['connected_open_cycle']+=1
                    candidates.append(dict(initial=entry.state(),terminal=u.state(),pairs=pairs[history[key]:],mapping=mapping(entry,u),all_originals_replaced=not(set(entry.agents)&set(u.agents)),entry_step=history[key]))
                if history[key]==0:
                    counts['initial_return']+=1
                break
            history[key]=j+1;states.append(u.state())
        else:counts['step_bound']+=1
    return dict(n=n,seed=seed+n,max_steps=max_steps,max_agents=max_agents,counts=dict(counts),candidates=candidates)

def growth(initial,steps=128,capacity=260):
    u=Universe.from_state(initial);u.capacity=capacity;u.fuel=steps;start=u.state();trace=[]
    for _ in range(steps):
        pairs=[p for p in u.active_pairs() if {u.agents[x] for x in p}=={'gamma','delta'}]
        if not pairs:break
        if len(u.agents)+2>capacity:break
        trace.append(native_step(u,pairs[0]))
    return dict(initial=start,terminal=u.state(),trace=trace,commutation_choices_remaining=[list(p) for p in u.active_pairs() if {u.agents[x] for x in p}=={'gamma','delta'}])

def cut_initial(initial,index):
    u=Universe.from_state(initial);a,b=map(tuple,initial['wires'][index]);del u.wires[a];del u.wires[b];u.validate();return u.state()

def experiment(screen):
    old=json.loads((ROOT/'g064_results.json').read_text());closed=[];cuts=[]
    for i,w in enumerate(old['witnesses']):
        closed.append(dict(witness=i+1,audit=return_audit(w['initial']),growth=growth(w['initial']),tight_capacity=growth(w['initial'],steps=128,capacity=8)))
        for j in range(len(w['initial']['wires'])):
            cuts.append(dict(witness=i+1,cut=j,audit=return_audit(cut_initial(w['initial'],j),depth=8,max_agents=16)))
    larger=[random_open(n) for n in (5,6)]
    return dict(objective='G-065',screen=screen,larger=larger,closed=closed,cuts=cuts,runtime_host_graph_edits=0)

def service_screen(old,max_steps=16,max_agents=20):
    """Two clean delta inputs, two aux marker ports, target is full restored open core plus receipt.
    All graph provisioning occurs before first rewrite. One first-pair schedule per design.
    """
    from itertools import combinations
    counts=Counter();examples={};successes=[]
    for wi,w in enumerate(old['witnesses']):
        for i,j in combinations(range(len(w['initial']['wires'])),2):
            core=Universe.from_state(w['initial']);core.fuel=max_steps;core.capacity=32
            for k in (i,j):
                a,b=map(tuple,w['initial']['wires'][k]);del core.wires[a];del core.wires[b]
            if len(rooted(core,1)[1])!=len(core.agents):counts['disconnected_core']+=1;continue
            boundary=sorted(free(core));assert len(boundary)==4
            for input_ports in combinations(boundary,2):
                if not any(p[1]==0 for p in input_ports):counts['no_principal_input']+=1;continue
                output_ports=[p for p in boundary if p not in input_ports]
                for marker_order in (output_ports,output_ports[::-1]):
                    u=Universe.from_state(core.state());tokens=[u.new_agent('delta') for _ in range(2)]
                    markers=[u.new_agent('gamma'),u.new_agent('delta')]
                    for p,x in zip(input_ports,tokens):u.connect(p,(x,0))
                    for p,x in zip(marker_order,markers):u.connect(p,(x,1))
                    initial=u.state();counts['designs']+=1;log=[];receipt_seen=False;restored_seen=False
                    for step in range(max_steps+1):
                        # Independent marker receipt must be the only marker wire.
                        receipt=all(x in u.agents for x in markers) and u.wires.get((markers[0],1))==(markers[1],1) and all((x,p) not in u.wires for x in markers for p in (0,2))
                        receipt_seen|=receipt
                        rem=set(u.agents)-set(markers)
                        if len(rem)==len(core.agents) and not (set(core.agents)|set(tokens))&rem:
                            sub=Universe(capacity=32,fuel=0,agents={x:u.agents[x] for x in rem},next_id=u.next_id)
                            for a,b in u.wires.items():
                                if a<b and a[0] in rem and b[0] in rem:sub.connect(a,b)
                            m=mapping(core,sub);restored_seen|=m is not None
                            if receipt and m is not None:
                                counts['success']+=1;successes.append(dict(witness=wi+1,cuts=[i,j],initial=initial,core=core.state(),terminal=u.state(),trace=log,mapping=m));break
                        if not u.active_pairs():label='quiescent';break
                        if step==max_steps:label='step_bound';break
                        if len(u.agents)>max_agents:label='population_bound';break
                        log.append(native_step(u,u.active_pairs()[0]))
                    else:raise AssertionError('unreachable')
                    if len(successes) and successes[-1]['initial']==initial:continue
                    counts[label]+=1;counts['receipt_seen']+=int(receipt_seen);counts['restored_core_seen']+=int(restored_seen)
                    examples.setdefault(label,dict(witness=wi+1,cuts=[i,j],initial=initial,core=core.state(),terminal=u.state(),trace=log,receipt_seen=receipt_seen,restored_seen=restored_seen))
    return dict(counts=dict(counts),max_steps=max_steps,max_agents=max_agents,examples=examples,successes=successes)

if __name__=='__main__':
    x=experiment(scan());x['service']=service_screen(json.loads((ROOT/'g064_results.json').read_text()));(ROOT/'g065_results.json').write_text(json.dumps(x,indent=2)+'\n');print(x['screen']['counts']);print([v['counts'] for v in x['larger']]);print(x['service']['counts'])
