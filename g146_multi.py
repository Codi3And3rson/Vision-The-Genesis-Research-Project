"""Finite multiple-readout inventory and direct native mixed-birth boundary transport."""
import json,random,itertools
from collections import Counter
from g146_birth import trial
from g145_rendezvous import clone,wires,same,certificate,native,Universe
from g144_conditional import MATCHES,matching
from g143_guard import product,insert,discharge
from g143_multi import boundary_projection,module

def append(u,v):
    m={a:u.new_agent(s) for a,s in sorted(v.agents.items())}
    for (a,i),(b,j) in wires(v):u.connect((m[a],i),(m[b],j))
    return m

def build(parent,orders,c,data):
    u=clone(parent);u.wires={};tap={};pp=[];rp=[];branches=[];resource_bounds=[];ref=clone(parent);rms=[];pulse=[]
    for order in orders:
        idx=MATCHES.index(matching(parent,order));branches.append(idx);resource_bounds.append(data['branches'][idx]['root_bound']);m=append(u,clone(data['resource']));rms.append(m);f=[(m[a],i) for a,i in data['ends']];rr=[[u.new_agent('delta') for _ in range(2)] for _ in order]
        for a,rs in zip(order,rr):
            for i,r in enumerate(rs,1):assert (a,i) not in tap;tap[a,i]=r
        for i,r in enumerate(rr):u.connect((r[0],2),f[i])
        for i,j in ((0,1),(2,3)):u.connect((rr[i][1],2),(rr[j][1],2))
        p=[tuple(sorted((order[i],order[j]))) for i,j in MATCHES[idx]];q=[tuple(sorted((rr[i][k],rr[j][k]))) for i,j in MATCHES[idx] for k in range(2)];pp+=p;rp+=q;pulse.append(dict(taps=p,relays=q))
        for z in p:ref.rewrite(*z)
    def end(p):return (tap[p],1) if p in tap else p
    for a,b in wires(parent):u.connect(end(a),end(b))
    for (a,i),r in tap.items():u.connect((a,i),(r,0))
    # Independent continuation by constructing chosen resource branch at allocated IDs.
    for m,idx in zip(rms,branches):
        v=clone(data['branches'][idx]['initial']);ref.agents.update({m[a]:s for a,s in v.agents.items()})
        for (a,i),(b,j) in wires(v):ref.connect((m[a],i),(m[b],j))
    ref.next_id=u.next_id;ref.validate();u.validate();assert same(certificate(u,pp+rp)[0],ref);assert same(native(u,pp+rp)[0],ref)
    return dict(parent=c['id'],branch=branches,root=u.state(),initial_projection=ref.state(),gate_pairs=[],tap_pairs=pp,relay_pairs=rp,bound=c['maximum']+sum(resource_bounds)+2*(len(pp)+len(rp)),pulses=pulse,parent_ids=sorted(parent.agents),product_ceiling=c['maximum']+sum(data['branches'][i]['recurrent_maximum'] for i in branches))

def sequential(r):
    u=clone(r['root']);pulses=r['pulses'];pending={tuple(q) for g in pulses for q in g['taps']+g['relays']};ref=clone(r['initial_projection']);trace=[];intervening=[];parent_steps=[];parent_ids=set(r['parent_ids'])
    for i,g in enumerate(pulses):
        if i:
            # One or more ordinary native steps between completed signal stages, where available.
            n=0;pn=0
            for _ in range(8):
                ready=sorted(set(u.active_pairs())-pending)
                if not ready:break
                q=next((q for q in ready if set(q)<=parent_ids),ready[0]);isparent=set(q)<=parent_ids;start=u.next_id;ref.next_id=start;assert u.rewrite(*q)==ref.rewrite(*q);trace.append(q);n+=1
                if isparent:parent_ids.difference_update(q);parent_ids.update(range(start,u.next_id));pn+=1
                assert same(certificate(u,pending)[0],ref)
            intervening.append(n);parent_steps.append(pn)
        for q in g['taps']+g['relays']:
            q=tuple(q);assert q in u.active_pairs();u.rewrite(*q);trace.append(q);pending.remove(q);parent_ids.difference_update(q);assert same(certificate(u,pending)[0],ref)
    assert not pending and same(u,ref);return dict(trace=trace,intervening=intervening,parent_steps=parent_steps)

def multi():
    data=json.load(open('g144_branches.json'));rng=random.Random(146002);rows=[];survey=[]
    for c in json.load(open('g136_cores.json'))['rows']:
        u=clone(c['min_state']);h=Counter();chosen=[];triple=None
        for j in range(1024):
            ds=[p for p in u.active_pairs() if u.agents[p[0]]==u.agents[p[1]]=='delta'];h[len(ds)]+=1
            if len(ds)>=4 and len(chosen)<3 and (not chosen or j-chosen[-1][0]>=24):chosen.append((j,u.state(),ds[:4]))
            if len(ds)>=6 and triple is None:triple=(j,u.state(),ds[:6])
            u.rewrite(*rng.choice(u.active_pairs()))
        if triple:chosen.append(triple)
        for j,st,ds in chosen:
            v=clone(st);orders=[]
            for k in range(0,len(ds),2):
                ts=tuple(sorted(ds[k]+ds[k+1]));orders.append(ts)
            r=build(v,orders,c,data);s=sequential(r);x=trial(r,'both',rng.randrange(2**32),steps=192);x['pulse_count']=len(orders);x['sequential']=s;x['pulses']=r['pulses'];x['product_ceiling']=r['product_ceiling'];x['frontier']=j;rows.append(x)
        survey.append(dict(parent=c['id'],active_delta_pair_hist=dict(h),selected=len(chosen)));print(c['id'],len(rows),flush=True)
    stats=Counter();counts=Counter()
    for r in rows:stats.update(r['stats']);counts.update(r['counts'])
    return dict(rows=rows,survey=survey,stats=dict(stats),counts=dict(counts))

def transport():
    cores=json.load(open('g136_cores.json'))['rows'];rng=random.Random(146003);rows=[];tot=Counter()
    for c in cores:
        v=clone(c['min_state']);chosen=0
        for j in range(128):
            ps=[q for q in v.active_pairs() if {v.agents[a] for a in q}=={'gamma','delta'}];
            if ps and chosen<16:
                parent=clone(v);resource=clone(cores[2]['min_state']);u,groups=product(parent,resource);mp=dict(zip(sorted(parent.agents),sorted(groups[0])));p=tuple(sorted(mp[a] for a in ps[0]));ref=clone(u);a,b=p
                if u.agents[a]=='delta':a,b=b,a
                endpoints=[(a,1),(a,2),(b,1),(b,2)];ws=[];slots=[]
                for i,e in enumerate(endpoints):
                    f=u.wires.get(e)
                    if f and f[0] not in p:ws.append((e,f));slots.append(i)
                rw=[w for w in wires(u) if w[0][0] in groups[1]];ms=[module(insert(u,w,z,'latent_gamma' if k%2 else 'direct_delta')) for k,(w,z) in enumerate(zip(ws,rw))];root=u.state();assert same(boundary_projection(u,ms),ref);assert p in u.active_pairs();n=u.next_id;assert u.rewrite(*p)=='gamma-delta';ref.next_id=n;assert ref.rewrite(*p)=='gamma-delta';assert same(boundary_projection(u,ms),ref)
                born=set(range(n,n+4));ids=set().union(*(m['live'] for m in ms));touch=[(i,u.wires[(n+i,0)]) for i in slots];assert all(f[0] in ids for i,f in touch);assert all(u.wires[(a,i)][0] in born for a in born for i in (1,2));assert len(touch)==len(slots)
                # Discharge guard-only events, preserving exact post-birth projection.
                after,steps,peak=discharge(u,ids);assert same(after,ref);tot['mixed_births']+=1;tot['principal_transports']+=len(touch);tot['newborn_aux_checks']+=8;tot['guard_steps']+=steps;rows.append(dict(parent=c['id'],frontier=j,root=root,pair=p,born=sorted(born),slots=slots,touches=touch,guard_ids=sorted(ids),projection_after=ref.state(),guard_steps=steps));chosen+=1
            v.rewrite(*rng.choice(v.active_pairs()))
    return dict(rows=rows,stats=dict(tot))
if __name__=='__main__':
    z=multi();json.dump(z,open('g146_multi.json','w'),indent=2);print(z['stats'],z['counts'],flush=True);t=transport();json.dump(t,open('g146_transport.json','w'),indent=2);print(t['stats'],flush=True)
