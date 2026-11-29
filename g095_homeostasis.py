"""G095: native population bounds and indexed register transport.
All graph edits occur during initialization; observers clone and enumerate.
"""
import json, random, itertools
from collections import Counter, deque
from genesis_kernel import Universe, ARITY
from g064_recurrence import canon, rooted, verify_mapping, native_step
from g094_register import fixture
from g094_general import sample, cycle

def all_mappings(a,b):
    if len(a.agents)!=len(b.agents) or not a.agents:return
    code,order=rooted(a,min(a.agents))
    if len(order)!=len(a.agents):return
    for root in b.agents:
        k,o=rooted(b,root)
        if k==code:
            m=dict(zip(order,o))
            if verify_mapping(a,b,m):yield m

def audit(initial, bound=24, limit=1200):
    """Explore unmodified native transitions until first overflow or closure.
    Overflow is a counterexample to this bound, not a proof of unboundedness.
    """
    u=Universe.from_state(initial);u.capacity=bound+2;u.fuel=1000000
    states=[u.state()];keys={canon(u):0};parents=[None];edges=[];counts=Counter();i=0
    def witness(j,tail=None):
        log=[]
        while parents[j] is not None:
            j,p=parents[j];log.append(p)
        log.reverse()
        if tail:log.append(tail)
        v=Universe.from_state(states[0]);trace=[native_step(v,p) for p in log]
        return dict(trace=trace,terminal=v.state())
    while i<len(states):
        if i>=limit:return dict(status='node_bound',states=len(states),expanded=i,**counts)
        v=Universe.from_state(states[i]);ps=v.active_pairs();row=[]
        if not ps:return dict(status='quiescent',states=len(states),expanded=i+1,witness=witness(i),**counts)
        for p in ps:
            w=Universe.from_state(v.state());w.rewrite(*p);counts['transitions']+=1
            if len(w.agents)>bound:return dict(status='overflow',states=len(states),expanded=i+1,witness=witness(i,p),**counts)
            k=canon(w)
            if k not in keys:keys[k]=len(states);states.append(w.state());parents.append((i,p))
            row.append(keys[k])
        edges.append(row);i+=1
    rev=[[] for _ in states]
    for x,row in enumerate(edges):
        for y in row:rev[y].append(x)
    back={0};todo=[0]
    while todo:
        for x in rev[todo.pop()]:
            if x not in back:back.add(x);todo.append(x)
    return dict(status='closed_recurrent' if len(back)==len(states) else 'closed_not_all_returnable',states=len(states),expanded=i,returnable=len(back),peak=max(len(s['agents']) for s in states),**counts)

def transport(entries,maxcuts=2):
    counts=Counter();witnesses=[];fixed_returns=[];seen=set()
    for i,r in enumerate(entries):
        initial=r['entry'];m0={int(k):v for k,v in r['mapping'].items()}
        for n in range(1,maxcuts+1):
            for cuts in itertools.combinations(range(len(initial['wires'])),n):
                u,orig,anchors=fixture(initial,cuts);counts['layouts']+=1
                if len(rooted(u,anchors[0])[1])!=len(u.agents):counts['disconnected']+=1;continue
                k=(i,canon(u));
                if k in seen:counts['duplicate']+=1;continue
                seen.add(k);a=Universe.from_state(u.state());u.fuel=1000;a.fuel=1000;u.capacity=a.capacity=64
                counts['tested']+=1;peak=len(u.agents);base=Universe.from_state(initial);ids={x:x for x in base.agents};pairs=[]
                for p in r['pairs']:
                    pair=tuple(sorted(ids[x] for x in p))
                    if pair not in u.active_pairs():counts['trace_interrupted']+=1;break
                    start=base.next_id;shift=u.next_id;base.rewrite(*p);u.rewrite(*pair);pairs.append(pair)
                    ids.update({x:shift+x-start for x in range(start,base.next_id)});peak=max(peak,len(u.agents))
                else:
                    maps=[m for m in all_mappings(a,u) if set(m[x] for x in anchors)==set(anchors)]
                    if not maps:counts['no_return']+=1;continue
                    if any(all(m[x]==x for x in anchors) for m in maps):
                        counts['fixed_register_return']+=1;fixed_returns.append(dict(entry=i,cuts=cuts,initial=a.state(),terminal=u.state(),pairs=pairs,anchors=anchors,peak=peak,mapping=next(m for m in maps if all(m[x]==x for x in anchors))));continue
                    m=maps[0];counts['nontrivial_register_return']+=1
                    witnesses.append(dict(entry=i,cuts=cuts,initial=a.state(),terminal=u.state(),pairs=pairs,mapping=m,anchors=anchors,peak=peak,permutation=[anchors.index(m[x]) for x in anchors],remaining_originals=sorted(orig&set(u.agents))))
    return dict(counts=dict(counts),witnesses=witnesses,fixed_returns=fixed_returns)

if __name__=='__main__':
    entries=json.load(open('g094_general.json'))['cycle_entries'];d=transport(entries);print(d['counts'],flush=True);open('g095_transport.json','w').write(json.dumps(d,indent=2)+'\n')
