"""Exact transient-emitter controls and bounded all-order topology search."""
from g185_research import *

def emitter(row,cycles=64):
    P=Universe.from_state(row['initial']);u=Universe.from_state(row['initial']);h=row['productive_hits'][0];ref=Universe.from_state(P.state());p0=set(P.agents)
    for p in row['trace'][:h['step']]:ref.rewrite(*p)
    m0=mapping(P,component(ref,set(h['parent'])));assert h['step']==3 and m0 and len(h['other'])==1
    waste=set(h['other'][0]);assert len(waste)==2 and set(component(ref,waste).agents.values())=={'epsilon'} and len(component(ref,waste).active_pairs())==1
    trace=[];m={a:a for a in P.agents};pairs=[];current=set(P.agents);counts=collections.Counter();peak=len(u.agents)
    for i in range(cycles):
        ref=Universe.from_state(P.state());old=set(current)
        for a,b in row['trace'][:3]:
            at=u.next_id;st=ref.next_id;rule=ref.rewrite(a,b);p=(m[a],m[b]);assert u.rewrite(*p)==rule;counts[rule]+=1;trace.append(list(p));peak=max(peak,len(u.agents))
            for x,y in zip(range(st,ref.next_id),range(at,u.next_id)):m[x]=y
        w=sorted(m[a] for a in waste);pairs.append(w);m={a:m[b] for a,b in m0.items()};current=set(m.values());assert not old&current and verify_mapping(P,component(u,current),m)
        assert set(u.agents)==current|set(sum(pairs,[])) and all(tuple(w) in u.active_pairs() for w in pairs)
    emitted=u.state();assert len(u.agents)==4+2*cycles
    for p in reversed(pairs):assert u.rewrite(*p)=='epsilon-epsilon';counts['epsilon-epsilon']+=1;trace.append(p)
    assert verify_mapping(P,u,m);check_ledger(P.state(),emitted,collections.Counter({'gamma-delta':cycles,'gamma-epsilon':cycles,'delta-epsilon':cycles}));check_ledger(P.state(),u.state(),counts)
    return dict(initial=P.state(),trace=trace,cycles=cycles,emission_steps=3*cycles,waste=pairs,emitted=emitted,final=u.state(),mapping=m,peak=peak,rules=dict(counts))

def exhaustive(root,target,depth=8,cap=2000):
    start=canon(root);wanted=canon(target)[0];P=start[0];front=[(root,[])];seen={start};stats=collections.Counter();hits=[];examples=[];status='closed';bydepth=[1]
    for t in range(1,depth+1):
        nxt=[]
        for u,trace in front:
            for p in u.active_pairs():
                v=Universe.from_state(u.state());v.rewrite(*p);stats['native_trials']+=1;key=canon(v)
                if key in seen:continue
                if len(seen)>=cap:status='cap';break
                seen.add(key);newtrace=trace+[list(p)];nxt.append((v,newtrace));stats['states']+=1
                if len(key)>1 and P in key:
                    parts=list(key);parts.remove(P);stats['parent_plus_other']+=1
                    if parts==[wanted]:hits.append(dict(trace=newtrace,final=v.state()))
                    if any(any(x[0]!='epsilon' for x in comp) for comp in parts):stats['non_epsilon_extra']+=1;examples.append(dict(trace=newtrace,final=v.state()))
            if status=='cap':break
        bydepth.append(len(nxt));front=nxt
        if status=='cap' or not front:break
    return dict(status=status,depth=depth,cap=cap,stats=dict(stats),bydepth=bydepth,hits=hits,examples=examples)

def fragments(screen,results):
    out=[]
    for i,x in enumerate(results):
        P=Universe.from_state(screen['rows'][i]['initial'])
        for e in x['examples']:
            u=Universe.from_state(e['final']);others=[];removed=False
            for cs in components(u):
                v=component(u,cs)
                if not removed and mapping(P,v):removed=True;continue
                st=v.state();tr=[]
                for _ in range(100):
                    ps=v.active_pairs()
                    if not ps:break
                    p=ps[0];v.rewrite(*p);tr.append(list(p))
                assert not v.agents;others.append(dict(initial=st,trace=tr,final=v.state()))
            assert removed;out.append(dict(root=i,trace=e['trace'],final=e['final'],other=others))
    return out

if __name__=='__main__':
    z=read('g185_screen.json');target=Universe.from_state(read('g064_results.json')['witnesses'][0]['initial']);emit=[emitter(r) for r in z['rows'] if r['productive_hits']];rows=[]
    for r in z['rows'][:z['exhaustive_roots']]:rows.append(exhaustive(Universe.from_state(r['initial']),target))
    open('g185_fragments.json','w').write(json.dumps(fragments(z,rows),separators=(',',':'))+'\n');out=dict(emitters=emit,exhaustive=rows,target=target.state());open('g185_closure.json','w').write(json.dumps(out,separators=(',',':'))+'\n');print('emitters',len(emit),'BFS',collections.Counter(r['status'] for r in rows),sum(r['stats'].get('native_trials',0) for r in rows),flush=True)
