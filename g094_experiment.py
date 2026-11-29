"""Exact small feedback graph audit and selected long recurrent traces."""
from g094_recycling import feedback_candidates
from g094_graph import graph,work_patterns
from g064_recurrence import canon,rooted,verify_mapping,native_step
from genesis_kernel import Universe
from collections import Counter
from pathlib import Path
import json

def exact_small():
    out=[]
    for u in feedback_candidates(6):
        memo={};visiting=set();term=set();diamonds=0;peak=6
        def visit(v):
            nonlocal diamonds,peak
            k=canon(v);peak=max(peak,len(v.agents))
            if k in memo:return memo[k]
            assert k not in visiting;visiting.add(k);ps=v.active_pairs()
            if not ps:term.add(k);r=Counter({0:1})
            else:
                r=Counter()
                for p in ps:
                    z=Universe.from_state(v.state());z.rewrite(*p)
                    r.update({d+1:c for d,c in visit(z).items()})
                for i,p in enumerate(ps):
                    for q in ps[i+1:]:
                        x=Universe.from_state(v.state());y=Universe.from_state(v.state());x.rewrite(*p);assert q in x.active_pairs();x.rewrite(*q);y.rewrite(*q);assert p in y.active_pairs();y.rewrite(*p);assert canon(x)==canon(y);diamonds+=1
            visiting.remove(k);memo[k]=r;return r
        lengths=visit(u);assert len(lengths)==len(term)==1
        out.append(dict(initial=u.state(),states=len(memo),paths=sum(lengths.values()),rewrites=next(iter(lengths)),diamonds=diamonds,peak=peak))
    return out

def repeat(r,cycles=256):
    a=Universe.from_state(r['initial']);a.capacity=16;a.fuel=cycles*len(r['pairs']);u=Universe.from_state(a.state());fixed=set(r['anchors'])|set(r['remaining_originals']);dynamic=set(a.agents)-fixed;ids={x:x for x in a.agents};records=[];peak=len(u.agents);minpop=peak;births=consumed=0
    # Repeat the explicitly mapped sequence, not a claim of scheduler independence.
    for i in range(cycles):
        old=set(u.agents)-fixed;start=u.next_id;log=[]
        for p in r['pairs']:
            q=tuple(ids[x] if x in ids else start+x-a.next_id for x in p)
            e=native_step(u,q);log.append(e);births+=len(e['born']);consumed+=len(e['consumed']);peak=max(peak,len(u.agents));minpop=min(minpop,len(u.agents))
        k,ao=rooted(a,r['anchors'][0]);kk,bo=rooted(u,r['anchors'][0]);assert k==kk;ids=dict(zip(ao,bo));assert verify_mapping(a,u,ids) and all(ids[x]==x for x in fixed) and not old&set(u.agents) and len(set(u.agents)-fixed)==len(dynamic)
        records.append(dict(cycle=i+1,mapping=ids.copy(),trace=log))
    return dict(initial=a.state(),terminal=u.state(),cycles=cycles,rewrites=u.tick,initial_agents=len(a.agents),final_agents=len(u.agents),peak=peak,minpop=minpop,births=births,consumed=consumed,fixed=sorted(fixed),dynamic=len(dynamic),records=records)

def experiment():
    x=json.load(open('g094_register.json'));small=exact_small();runs=[repeat(r) for r in x['witnesses']];return dict(small=small,runs=runs)
if __name__=='__main__':
    d=experiment();Path('g094_results.json').write_text(json.dumps(d,indent=2)+'\n');print('small',len(d['small']),{k:sum(r[k] for r in d['small']) for k in ('states','paths','diamonds')},Counter(r['rewrites'] for r in d['small']));print('runs',[{k:v for k,v in r.items() if k not in ('initial','terminal','records')} for r in d['runs']])
