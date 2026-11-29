"""Native consumer coupling: finite preinstalled receivers, not full parent return."""
from g186_transducer import *
from g184_research import quote3,context3,build

def coupling(target,depth,m,side,ref,seed=187001):
    G,gr,_=quote3(target);D,dr=payload(fulltree(depth));D.agents={a:'delta' if s=='gamma' else s for a,s in D.agents.items()}
    u,_,_,_,_,gm,dm=prepare_from_payloads(G,gr,D,dr);P=Universe.from_state(u.state());u.capacity=100000
    contexts=[];leaves=sorted(a for a in D.agents if D.agents[a]=='epsilon')
    for a in leaves[:m]:
        e=dm[a];p=u.wires[e,0];disconnect(u,(e,0),p);del u.agents[e]
        h=u.new_agent('gamma');c=u.new_agent('epsilon');start=u.next_id;ctx,_=context3(u,len(target.agents));contexts.append((ctx,set(range(start,u.next_id))))
        u.connect(p,(h,0));u.connect((h,side),(ctx,0));u.connect((h,3-side),(c,0));dm[a]=h
    initial=u.state();old=set(u.agents);trace=[];counts=collections.Counter();rng=random.Random(seed)
    def step(p):
        rule=u.rewrite(*p);trace.append(list(p));counts[rule]+=1;return rule
    def drain(live):
        while True:
            ps=[p for p in u.active_pairs() if set(p)<=live]
            if not ps:return
            p=rng.choice(ps);at=u.next_id;step(p);live.difference_update(p);live.update(range(at,u.next_id))
    at=u.next_id;step((1,2));p,q,r,s=range(at,at+4)
    drain(set(gm.values())|{q});drain(set(dm.values())|{s});parent=set(rooted(u,r)[1]);pm=mapping(P,component(u,parent))
    if not pm:return None
    assert len(parent&old)==m and all(u.agents[a]=="epsilon" for a in parent&old);emission_end=len(trace);parent_state=component(u,parent).state();job=set(u.agents)-parent
    protected=set().union(*(ci for _,ci in contexts))|{a for a in job if u.agents[a]=='epsilon'}
    drain(job-protected);copy_end=len(trace);groups=[];outputs=[]
    for ctx,ci in contexts:
        ids=set(rooted(u,ctx)[1]);assert ci<=ids and not ids&parent
        root,p0=u.wires[ctx,0];assert p0==0 and rooted(component(u,ids-ci),root)[0]==rooted(G,gr)[0];groups.append(sorted(ids))
    assert len(set(sum(groups,[])))==sum(map(len,groups))
    for ids in groups:
        v=Universe.from_state(ref['initial']);mp=mapping(v,component(u,set(ids)));assert mp
        for a,b in ref['trace']:
            sa=v.next_id;sb=u.next_id;rule=v.rewrite(a,b);assert step((mp[a],mp[b]))==rule;mp.update(zip(range(sa,v.next_id),range(sb,u.next_id)))
        out={mp[a] for a in v.agents};assert mapping(target,component(u,out)) and not out&old;outputs.append(sorted(out))
    decode_end=len(trace);outset=set(sum(outputs,[]));drain(set(u.agents)-parent-outset)
    assert set(u.agents)==parent|outset and all(component(u,parent).state()[k]==parent_state[k] for k in ('agents','wires'))
    assert not mapping(Universe.from_state(initial),component(u,parent)) and not free(u);check_ledger(initial,u.state(),counts)
    return dict(target=target.state(),baseline=P.state(),initial=initial,trace=trace,final=u.state(),depth=depth,receivers=m,side=side,seed=seed,emission_end=emission_end,copy_end=copy_end,decode_end=decode_end,parent=sorted(parent),outputs=outputs,groups=groups,rules=dict(counts))

def run():
    rows=[]
    for label,target in [('g064',Universe.from_state(read('g064_results.json')['witnesses'][0]['initial'])),('g174',Universe.from_state(read('g174_daughters.json')['rows'][0]['root']))]:
        ref=build(target,187001,False)
        for d in (1,2,3):
            for m in sorted({1,2**d}):
                for side in (1,2):
                    z=coupling(target,d,m,side,ref,187100+10*d+m)
                    if z is not None:break
                assert z is not None;z['label']=label;rows.append(z);print(label,d,m,side,len(z['trace']),flush=True)
    return dict(rows=rows)
if __name__=='__main__':
    z=run();open('g187_coupling.json','w').write(json.dumps(z,separators=(',',':'))+'\n')
