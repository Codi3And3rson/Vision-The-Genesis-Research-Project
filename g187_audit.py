"""Native certificates, continuations and fair-cycle exclusion controls."""
from g187_research import *
from g165_causal import Tagged

def lift(u,ref,ids,trace,outtrace):
    v=Universe.from_state(ref);v.capacity=100000;v.fuel=1000000;m=mapping(v,component(u,set(ids)));assert m
    for a,b in trace:
        sa=v.next_id;sb=u.next_id;rule=v.rewrite(a,b);pair=[m[a],m[b]];assert u.rewrite(*pair)==rule;outtrace.append(pair);m.update(zip(range(sa,v.next_id),range(sb,u.next_id)))
    return v,{m[a] for a in v.agents}

def continuation(row):
    u=Universe.from_state(row['final']);target=Universe.from_state(row['target']);trace=[];parent=set(row['parent']);new=[]
    for ids in row['outputs']:
        if row['label']=='g064':
            src=read('g064_results.json')['witnesses'][0];current=set(ids)
            for _ in range(32):
                v,current=lift(u,src['initial'],current,src['pairs'],trace);assert mapping(target,component(u,current))
        else:
            src=read('g174_daughters.json')['rows'][0];v,current=lift(u,src['root'],ids,src['trace'],trace);assert mapping(v,component(u,current))
        assert not set(ids)&current;new.append(sorted(current))
    # Resume one full ordinary G-186 cycle without touching any viable output.
    h=next(r for r in read('g186_hereditary.json')['rows'] if r['label']==row['label'] and r['depth']==row['depth']) if row['depth']<=2 else None
    if h is None:
        G,gr,_=quote3(target);h=trial_payload(G,gr,row['depth'],187002,1)
    before=len(trace);v,parent2=lift(u,h['initial'],parent,h['trace'][:h['cycles'][0]['end']],trace);assert mapping(Universe.from_state(row['baseline']),component(u,parent2)) and not parent&parent2
    assert set(u.agents)==parent2|set(sum(new,[]));return dict(trace=trace,final=u.state(),outputs=new,parent=sorted(parent2),daughter_steps=before,parent_steps=len(trace)-before)

def verify_coupling(row):
    u=Universe.from_state(row['initial']);P=Universe.from_state(row['baseline']);D=Universe.from_state(row['target']);counts=collections.Counter();n=len(D.agents);k=2**row['depth'];m=row['receivers'];c=39*n//2-1;E=sum(s=='epsilon' for s in D.agents.values())
    assert len(u.agents)==len(P.agents)+36*n*m and len(P.agents)==13*n+2*k
    assert row['emission_end']==c+2*k and row['copy_end']-row['emission_end']==(k-1)*c and row['decode_end']-row['copy_end']==m*(32*n+E-1) and len(row['trace'])-row['decode_end']==(k-m)*c
    for i,p in enumerate(row['trace'],1):
        counts[u.rewrite(*p)]+=1
        if i==row['emission_end']:assert mapping(P,component(u,set(row['parent'])))
        if i==row['copy_end']:
            for ids in row['groups']:assert len(rooted(u,ids[0])[1])==49*n-2 and set(rooted(u,ids[0])[1])==set(ids)
    assert u.state()==row['final'] and dict(counts)==row['rules'] and not free(u)
    assert mapping(P,component(u,set(row['parent']))) and len(row['outputs'])==m
    for ids in row['outputs']:assert mapping(D,component(u,set(ids))) and not set(ids)&{a for a,s in row['initial']['agents']}
    assert not mapping(Universe.from_state(row['initial']),component(u,set(row['parent'])))
    return len(row['trace'])

def sterile(row,seed):
    P=Universe.from_state(row['initial']);P.capacity=100000;P.fuel=1000000;cyc=row['trace'][:row['cycles'][0]['end']];registry={};r=Tagged(P,registry);rng=random.Random(seed);prefix=[];events=[]
    for _ in range(min(24,len(cyc))):
        p=rng.choice(r.u.active_pairs());prefix.append(list(p));events.append(r.step(p))
    s=Tagged(P,registry);history=[];periods=0;target=set(events)
    while not target<=set(history):
        m=mapping(P,s.u);old=set(s.u.agents);assert m;v=Universe.from_state(P.state())
        for a,b in cyc:
            sa=v.next_id;sb=s.u.next_id;v.rewrite(a,b);history.append(s.step((m[a],m[b])));m.update(zip(range(sa,v.next_id),range(sb,s.u.next_id)))
        assert mapping(P,s.u) and not old&set(s.u.agents);periods+=1;assert periods<=len(events)
    residual=[e for e in history if e not in target]
    for e in residual:r.step_event(e)
    assert r.tagged_state()==s.tagged_state() and mapping(P,r.u)
    return dict(seed=seed,prefix=prefix,periods=periods,cycle_length=len(cyc),residual=len(residual),events=len(history))

def run():
    z=read('g187_coupling.json');continuations=[];ster=[]
    for i,row in enumerate(z['rows']):
        verify_coupling(row);a=continuation(row);continuations.append(a);print('coupled',i,a['daughter_steps'],a['parent_steps'],flush=True)
    for i,row in enumerate(read('g186_transducer.json')['rows']+read('g186_hereditary.json')['rows']):
        a=sterile(row,187300+i);ster.append(a);print('sterile',i,a['periods'],a['events'],flush=True)
    return dict(continuations=continuations,sterile=ster)
if __name__=='__main__':
    z=run();open('g187_audit.json','w').write(json.dumps(z,separators=(',',':'))+'\n')
