"""Dormancy synthesis by two-edge switches and gated inverse insertions.
All graph construction is offline; only Universe.rewrite executes a candidate.
"""
from collections import Counter
from itertools import combinations, product
import json, random
from pathlib import Path
from genesis_kernel import Universe
from g082_inverse import edges, build, key, inverse_ann, audit_direct
from g081_handoff import audit as carrier_audit
ROOT=Path(__file__).resolve().parent

def switches(es, i,j):
    a,b=es[i];c,d=es[j]; rest=[x for k,x in enumerate(es) if k not in (i,j)]
    for pairs in (((a,c),(b,d)),((a,d),(b,c))):
        yield tuple(sorted([*rest,*(tuple(sorted(x)) for x in pairs)]))

def candidate(kinds,es,fixtures):
    # Original core loop and input trigger, receiver markers protected.
    if ((1,0),(2,0)) not in es or ((1,1),(1,2)) not in es:return
    if sum(a[1]==b[1]==0 for a,b in es)!=1:return
    if len(fixtures)==4 and (tuple(sorted(((fixtures[1],1),(fixtures[2],1)))) not in es or tuple(sorted(((fixtures[1],2),(fixtures[3],1)))) not in es):return
    u=build(kinds,es);u.capacity=40;u.fuel=28
    k=key(u,fixtures)
    if k is not None:return u,k

def walk(u,fixtures,mode):
    v=Universe.from_state(u.state());floor=v.next_id;received=False;trace=[];coupled=False
    for _ in range(v.fuel+1):
        ps=v.active_pairs();rec=fixtures[1] if mode=='carrier' else fixtures[0]
        hit=next((p for p in ps if rec in p),None)
        if mode=='carrier':
            dock,rec,m,k=fixtures;a=v.wires.get((dock,1));a=a[0] if a and a[1]==0 else -1
            ready=a>=floor and v.agents.get(a)=='delta' and v.wires.get((a,1))==(a,2)
            if any(set(p)&{dock,m,k} for p in ps):return 'unsafe',trace
            if hit:
                c=next(x for x in hit if x!=rec)
                if not (ready and c>=floor and c!=a and v.agents[c]=='gamma' and v.wires.get((c,1))==(c,2) and set(v.agents)=={dock,rec,m,k,a,c} and ps==[hit]):return 'unsafe',trace
                received=True
            if not ps:return ('strict' if received and ready and set(v.agents)=={dock,m,k,a} and v.wires.get((m,1))==(k,1) else 'terminal_reject'),trace
        else:
            if hit:
                a=next(x for x in hit if x!=rec)
                return ('strict' if a>=floor and v.agents[a]=='delta' and v.wires.get((a,1))==(a,2) and set(v.agents)=={a,rec} and ps==[hit] else 'unsafe'),trace
            if not ps:return 'terminal_reject',trace
        if not v.fuel:return 'fuel_bound',trace
        p=ps[0]
        if {v.agents[x] for x in p}=={'gamma','delta'} and len(v.agents)+2>v.capacity:return 'capacity_bound',trace
        v.rewrite(*p);trace.append(p)
    raise AssertionError

def variants(u,fixtures,expanded=False):
    es=edges(u); protected={((1,0),(2,0)),((1,1),(1,2))}
    if len(fixtures)==4:
        _,r,m,k=fixtures;protected|={tuple(sorted(((r,1),(m,1)))),tuple(sorted(((r,2),(k,1))))}
    active=[i for i,(a,b) in enumerate(es) if a[1]==b[1]==0 and (a,b) not in protected]
    # Recursively switch each unwanted active wire; do not disturb the input or markers.
    def rec(w,depth):
        bad=[i for i,(a,b) in enumerate(w) if a[1]==b[1]==0 and (a,b) not in protected]
        if not bad:yield w;return
        if depth==0:return
        i=bad[0]
        for j,e in enumerate(w):
            if j==i or e in protected:continue
            for q in switches(w,i,j):
                if sum(a[1]==b[1]==0 for a,b in q)<sum(a[1]==b[1]==0 for a,b in w):yield from rec(q,depth-1)
    yield from rec(es,len(active))

def search(mode,expanded_count=0,base_count=None):
    base=json.loads((ROOT/f'g082_ancestry_{mode}.json').read_text())['rows'];seen=set();stats=Counter();rows=[];winners=[];near=[];rng=random.Random(8301)
    if base_count is not None:
        ordered=sorted(base,key=lambda b:len(b['initial']['agents']));smallest=[b for b in ordered if len(b['initial']['agents'])==len(ordered[0]['initial']['agents'])];rest=[b for b in ordered if len(b['initial']['agents'])!=len(ordered[0]['initial']['agents'])];base=smallest+rng.sample(rest,max(0,min(len(rest),base_count-len(smallest))))
    stats['base_rows']=len(base)
    def check(kinds,es,fixtures,tag):
        cv=candidate(kinds,es,fixtures)
        if cv is None:return
        u,k=cv
        if k in seen:return
        seen.add(k);stats['configurations']+=1;stats[tag]+=1
        verdict,trace=walk(u,fixtures,mode);stats['walk_'+verdict]+=1
        # A single actual bad schedule is a definitive rejection. All other cases get full audit.
        row=dict(initial=u.state(),fixtures=fixtures,screen=verdict,trace=trace,family=tag)
        if verdict not in ('unsafe','terminal_reject'):
            r=carrier_audit(u,fixtures,limit=1000) if mode=='carrier' else audit_direct(u,fixtures[0],limit=1000)
            c=r['counts'];row['audit']=c;row['states']=r['states'];stats['full_audits']+=1;stats['audited_states']+=r['states'];stats.update({'audit_'+k:v for k,v in c.items()})
            if c.get('strict',0) and c['strict']==sum(c.values()):winners.append(dict(row=row,result=r));stats['universal']+=1
            elif c.get('unsafe',0) or c.get('terminal_reject',0):stats['rejected']+=1
            else:stats['inconclusive']+=1
            if c.get('strict',0):near.append(dict(row=row,result=r))
        else:stats['rejected']+=1
        rows.append(row)
    for b in base:
        u=Universe.from_state(b['initial']);f=tuple(b['fixtures']);kinds=tuple(u.agents.items())
        for es in variants(u,f):
            check(kinds,es,f,'switch')
            if len(u.agents)<=8 or mode=='carrier':
                for a,k in kinds:
                    if a in (1,2,*f):continue
                    check(tuple((i,('delta' if t=='gamma' else 'gamma') if i==a else t) for i,t in kinds),es,f,'switch_retype')
    print(mode,'first',dict(stats),flush=True)
    # Sample an additional wire switch around dormant candidates, or insert inverse annihilation
    # on an early active wire and another wire, then suppress the new active pair by switches.
    if expanded_count:
        seedrows=list(rows); attempts=0;start=len(seen)
        while len(seen)-start<expanded_count and attempts<expanded_count*30:
            attempts+=1
            if attempts%2:
                b=rng.choice(seedrows);u=Universe.from_state(b['initial']);f=tuple(b['fixtures']);es=edges(u);ij=rng.sample(range(len(es)),2);q=rng.choice(list(switches(es,*ij)));kinds=list(u.agents.items())
                if rng.random()<.5:
                    i=rng.choice([j for j,(a,k) in enumerate(kinds) if a not in (1,2,*f)]);a,k=kinds[i];kinds[i]=(a,'delta' if k=='gamma' else 'gamma')
                check(tuple(kinds),q,f,'extra_switch')
            else:
                b=rng.choice(base);u=Universe.from_state(b['initial']);f=tuple(b['fixtures']);es=edges(u);early=[e for e in es if e[0][1]==e[1][1]==0 and e!=((1,0),(2,0))];e=rng.choice(early);other=rng.choice([x for x in es if x!=e and x not in (((1,0),(2,0)),((1,1),(1,2))) ]);v,_=rng.choice(list(inverse_ann(u,e,other)));vs=list(variants(v,f))
                if vs:check(tuple(v.agents.items()),rng.choice(vs),f,'inverse_gate')
    return dict(mode=mode,summary=dict(stats),rows=rows,winners=winners,near=near)
if __name__=='__main__':
    import sys
    m=sys.argv[1];r=search(m,int(sys.argv[2]),int(sys.argv[3]) if len(sys.argv)>3 else None);(ROOT/f'g083_{m}.json').write_text(json.dumps(r,separators=(',',':'))+'\n');print(m,r['summary'],flush=True)
