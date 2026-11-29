"""Native active motif recycling and bounded synthesis."""
from g163_research import *

def phase_states():
    c=load('g162_phase.json')['certificate'];u=clone(c['root']);states=[u.state()]
    for p in c['trace']:u.rewrite(*p);states.append(u.state())
    return states,c['trace']

def motif_stats(root,trace):
    u=clone(root);old=set(u.agents);stats=collections.Counter();hist=[]
    for pair in trace:
        before=blocks(u);touched={b for b in before if set(b)&set(pair)};p=phi(u);rule=u.rewrite(*pair);after=blocks(u);created=after-before;destroyed=before-after;assert destroyed==touched
        mix=rule=='gamma-delta';k=(1-(phi(u)-p))//4
        assert len(destroyed)<=2 and len(created)>=int(mix)
        if mix:assert len(created)==1
        if k:assert len(destroyed)<=1
        stats.update(events=1,mixed=int(mix),defect=k,created=len(created),destroyed=len(destroyed),mixed_destroyed=len(destroyed)*mix,mixed_recycling=int(mix and bool(destroyed)),newborn_consumed=len(set(pair)-old))
        hist.append([len(u.agents),phi(u),len(after),len(destroyed),len(created),k])
    assert len(blocks(u))-len(blocks(root))==stats['created']-stats['destroyed']
    return u,dict(stats),hist

def control(seed,interval,k):
    states,tr=phase_states();i,j=interval;s=clone(states[i]);e=clone(states[j]);prefix=tr[i:j];d,_=phase_data();rng=random.Random(seed)
    used={a for pair in prefix for a in pair};safe=[w for w in wires(s) if all(p and a not in used and a not in block_agents(s) for a,p in w) and cls(s,w[0])!=cls(s,w[1])]
    assert safe and len(blocks(s))>0 and phi(s)==phi(e) and collections.Counter(s.agents.values())==collections.Counter(e.agents.values())
    for z in range(100):
        q,D,events,_,_=build(d,k,2,k,seed*100+z);mx={a for p in events if q.agents[p[0]]!=q.agents[p[1]] for a in p}
        ws=[w for w in wires(q) if all(p and a in mx for a,p in w) and cls(q,w[0])!=cls(q,w[1])]
        cuts=min(len(safe),len(ws),max(1,inactive(q)//2))
        if not cuts:continue
        marks=rng.sample(ws,cuts);edges=rng.sample(safe,cuts);flips=[cls(q,w[0])!=cls(s,x[0]) for w,x in zip(marks,edges)]
        P,qm,S,_=graft_many(q,s,marks,edges,flips)
        if len(components(P))!=1:continue
        dm={a:qm[a] for a in D.agents};sm=dict(zip(sorted(s.agents),sorted(S)));P.capacity=10000;P.fuel=1000000;v=clone(P);trace=[];ref=clone(s)
        for p in prefix:
            pair=tuple(sm[a] for a in p);n=v.next_id;rn=ref.next_id;v.rewrite(*pair);ref.rewrite(*p);trace.append(pair)
            for a in p:del sm[a]
            sm.update(zip(range(rn,ref.next_id),range(n,v.next_id)))
        if len(components(v))!=1:continue
        for p in events:
            pair=tuple(qm[a] for a in p);v.rewrite(*pair);trace.append(pair)
        F=set(dm.values());assert F in components(v);D2=sub(v,F);R=sub(v,set(v.agents)-F)
        if len(components(R))!=1:continue
        assert verify_mapping(D,D2,dm);assert collections.Counter(P.agents.values())==collections.Counter(R.agents.values()) and phi(P)==phi(R)
        final,stats,hist=motif_stats(P,trace);assert final.state()==v.state();assert stats['defect']==k+1 and len(trace)==phi(D2)+4*(k+1)
        assert stats['destroyed'] and len(blocks(P))>=len(blocks(s))
        w=clone(D2);cont=[]
        for _ in range(128):
            p=rng.choice(w.active_pairs());w.rewrite(*p);cont.append(p);assert 12<=len(w.agents)<=52
        assert not F&set(w.agents)
        return dict(seed=seed,interval=interval,k=k+1,cuts=cuts,root=P.state(),trace=trace,final=v.state(),daughter_ids=sorted(F),stats=stats,hist=hist,parent_blocks=len(blocks(P)),remainder_blocks=len(blocks(R)),daughter_blocks=len(blocks(D2)),inactive_initial=inactive(P),inactive_final=inactive(R),returning=bool(mapping(P,R)),continuation=cont,continuation_final=w.state())
    raise RuntimeError('no connected control')

def inverse_mixed(u,b):
    p,q,r,s=b;removed=set(b);v=Universe(capacity=10000,fuel=1000000);v.agents={a:s for a,s in u.agents.items() if a not in removed};v.next_id=u.next_id
    x,y=v.new_agent('gamma'),v.new_agent('delta');mp={(p,0):(x,1),(q,0):(x,2),(r,0):(y,1),(s,0):(y,2)}
    for a,b in wires(u):
        if a[0] in removed and a not in mp:continue
        if b[0] in removed and b not in mp:continue
        v.connect(mp.get(a,a),mp.get(b,b))
    v.connect((x,0),(y,0));v.validate();assert len(v.wires)==3*len(v.agents);return v,(x,y)

def inverse_ann(u,sp,e,f):
    v=clone(u);v.capacity=10000;v.fuel=1000000
    for a,b in (e,f):assert v.wires.pop(a)==b and v.wires.pop(b)==a
    x,y=[v.new_agent(sp) for _ in range(2)];v.connect((x,0),(y,0));v.connect((x,1),e[0]);v.connect((y,2 if sp=='gamma' else 1),e[1]);v.connect((x,2),f[0]);v.connect((y,1 if sp=='gamma' else 2),f[1]);return v,(x,y)

def inverse_audit(root,trace):
    u=clone(root);stats=collections.Counter()
    for pair in trace:
        old=clone(u);p=phi(u);n=u.next_id;sp=[u.agents[a] for a in pair];external=[u.wires[a,i] for a in pair for i in (1,2) if u.wires[a,i][0] not in pair];u.rewrite(*pair)
        if sp[0]!=sp[1]:
            b=next(b for b in blocks(u) if set(b)==set(range(n,u.next_id)));v,q=inverse_mixed(u,b);stats['mixed_inverse']+=1
        elif len(external)==4:
            a,b=pair;e=(old.wires[a,1],old.wires[b,2 if sp[0]=='gamma' else 1]);f=(old.wires[a,2],old.wires[b,1 if sp[0]=='gamma' else 2]);v,q=inverse_ann(u,sp[0],e,f);stats['ann_inverse_four_exterior']+=1
        else:stats['ann_inverse_omitted_internal']+=1;continue
        assert canon(v)==canon(old) and phi(v)==p;v.rewrite(*q);assert canon(v)==canon(u)
    return dict(stats)

def run_controls():
    controls=[];tot=collections.Counter();audit=collections.Counter();states,tr=phase_states();audit.update(inverse_audit(clone(states[0]),tr))
    for j,interval in enumerate([(9,13),(21,25),(26,30),(41,45),(42,46)]):
        for k in (0,1):
            for i in range(2):
                r=control(164000+j*100+k*10+i,interval,k);controls.append(r);tot.update(r['stats']);audit.update(inverse_audit(clone(r['root']),r['trace']));print('control',j,k,i,r['parent_blocks'],r['remainder_blocks'],r['stats'],flush=True)
    save('g164_controls.json',dict(rows=controls,totals=dict(tot),inverse_audit=dict(audit)))
if __name__=='__main__':run_controls()
