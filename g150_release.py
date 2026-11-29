"""Finite transmission with a resource compartment that renews before source release."""
import json,random,collections
from pathlib import Path
from g143_guard import clone,components,wires,same,insert,discharge
from g144_conditional import contract,native_completion
from g139_search import classify
from g135_identity import canon,State
from g135_certify import instantiate
from g134_demo import reference,mapped
from g123_routing import fixed_transducer
from g119_period import phase_graph
from g136_cores import extrema
import networkx as nx

def load(f):return json.loads(Path(f).read_text())
def sub(u,ids):
    v=clone(u);v.agents={a:s for a,s in u.agents.items() if a in ids};v.wires={a:b for a,b in u.wires.items() if a[0] in ids and b[0] in ids};v.validate();return v

def detached(u,colors,blocked):
    active=u.active_pairs();return [c for c in components(u) if not c&blocked and all(colors[a]=='R' for a in c) and any(set(q)<=c for q in active)]

def setup(r):
    u=clone(r['root']);ref=clone(r['initial_projection']);pp=set(map(tuple,r['taps']));rp=set(map(tuple,r['relay_pairs']));pending=pp|rp;relay={a for p in r['relays'] for a in p};resource={a for a,s in load('g144_branches.json')['resource']['agents']};colors={a:'R' if a in resource else 'I' if a in relay else 'P' for a in u.agents};assert same(contract(u,pending),ref);return u,ref,pp,rp,pending,colors

def step(u,ref,pending,colors,q):
    n=u.next_id;c={colors[a] for a in q};special=q in pending;rule=u.rewrite(*q)
    for a in q:del colors[a]
    if special:assert rule=='delta-delta';pending.remove(q);assert n==u.next_id
    else:
        assert len(c)==1 and 'I' not in c;ref.next_id=n;assert ref.rewrite(*q)==rule
        colors.update({a:next(iter(c)) for a in range(n,u.next_id)})
    assert same(contract(u,pending),ref) and len(u.agents)==len(ref.agents)+2*len(pending)
    return rule

def certificate(v,core,seed):
    z=classify(clone(v),random.Random(seed),limit=160);assert z['status']=='bounded',z['status'];w=dict(initial=z['entry'],trace=z['trace'],mapping=z['mapping']);u=clone(w['initial']);t=fixed_transducer(u,w['trace'],{int(a):b for a,b in w['mapping'].items()});g=phase_graph(t);assert nx.is_strongly_connected(g);lo=extrema(g,[-x for x in t['weights']]);mn,seq=instantiate(w,lo['counts']);assert (z['minimum'],z['maximum'])==(12,52);match=canon(mn)==canon(clone(core['min_state']));return dict(witness=w,prefix=z['prefix'],minimum=z['minimum'],maximum=z['maximum'],minimum_attainment=seq,minimum_matches_core264=match)

def holdout(r,seed,core,renewal=1024):
    rng=random.Random(seed);u,ref,pp,rp,pending,colors=setup(r);blocked={a for p in pp for a in p};trace=[];peak=len(u.agents);bound=r['bound'];root=u.state();sep=None
    while len(trace)<512:
        q=rng.choice([p for p in u.active_pairs() if p not in pp]);assert q not in pending # with both taps blocked, no relay can fire
        step(u,ref,pending,colors,q);trace.append(q);peak=max(peak,len(u.agents));assert peak<=bound
        cs=detached(u,colors,blocked)
        if cs:sep=cs[0];break
    assert sep is not None and pending==pp|rp;first=len(trace);v=sub(u,sep);before=v.state();cert=certificate(v,core,seed+1);frozen=sub(u,set(u.agents)-sep);frozen_initial=frozen.state();recipient=set(sep);lo=len(v.agents);hi=lo;first_ids=set(sep);turn=None
    # Run only the already detached recipient; verify exact independent projection and untouched complement.
    for i in range(renewal):
        q=rng.choice(v.active_pairs());assert q in u.active_pairs() and set(q)<=recipient;v.next_id=u.next_id;n=u.next_id;rule=step(u,ref,pending,colors,q);assert v.rewrite(*q)==rule;recipient.difference_update(q);recipient.update(range(n,u.next_id));trace.append(q);assert same(sub(u,recipient),v) and same(sub(u,set(u.agents)-recipient),frozen);lo=min(lo,len(v.agents));hi=max(hi,len(v.agents));assert 12<=lo<=hi<=52;peak=max(peak,len(u.agents));assert peak<=bound
        if turn is None and not first_ids&recipient:turn=i+1
    assert turn is not None and pp<=set(u.active_pairs());endhold=len(trace);before_release=v.state()
    # Native completion with no reattachment or resets; only selected event order is external.
    while pending:
        p=rng.choice(sorted(pending&set(u.active_pairs())));step(u,ref,pending,colors,p);trace.append(p);assert same(sub(u,recipient),v);peak=max(peak,len(u.agents));assert peak<=bound
    assert same(u,ref);release=len(trace)-endhold;assert release==6
    for _ in range(128):
        q=rng.choice(u.active_pairs());step(u,ref,pending,colors,q);trace.append(q);peak=max(peak,len(u.agents));assert peak<=bound
    return dict(parent=r['parent'],branch=r['branch'],seed=seed,root=root,bound=bound,peak=peak,taps=sorted(pp),relay_pairs=sorted(rp),detached_at=first,receiver=before,receiver_ids=sorted(sep),receiver_certificate=cert,frozen=frozen_initial,renewal_steps=renewal,receiver_turnover=turn,receiver_observed_min=lo,receiver_observed_max=hi,receiver_before_release=before_release,release_steps=release,trace=trace,output=u.state(),projection_checks=len(trace)+1,final_components=len(components(u)))

def native_guard(r,seed,depth):
    u,ref,pp,rp,pending,colors=setup(r);rng=random.Random(seed);a,b=sorted(pp);g=insert(u,tuple((x,0) for x in a),tuple((x,0) for x in b),'latent_gamma');ids=set(g['ids']);source=g['source'];assert source
    for _ in range(depth-1):
        x,y=source;aux=((x,1),(x,2));assert u.wires[aux[0]]==aux[1];g=insert(u,((x,0),(y,0)),aux,'latent_gamma');ids.update(g['ids']);source=g['source']
    initial_ids=set(ids);root=u.state();v,work,_=discharge(u,ids);assert work==4*depth and same(contract(v,pending),ref);trace=[];peak=len(u.agents);bound=r['bound']+6*depth;guard_steps=0;first_tap=None;sep=None;completed=None;blocked={a for p in pp for a in p};guard_end=None
    for i in range(384):
        q=rng.choice(u.active_pairs());n=u.next_id
        if set(q)<=ids:
            u.rewrite(*q);ids.difference_update(q);ids.update(range(n,u.next_id));guard_steps+=1
            if not ids:guard_end=i+1
        else:
            assert not set(q)&ids
            if q in pending:
                if q in pp and first_tap is None:first_tap=i+1
                u.rewrite(*q);pending.remove(q)
                for a in q:del colors[a]
            else:
                c={colors[a] for a in q};assert len(c)==1 and 'I' not in c;rule=u.rewrite(*q);ref.next_id=n;assert ref.rewrite(*q)==rule
                for a in q:del colors[a]
                colors.update({a:next(iter(c)) for a in range(n,u.next_id)})
        trace.append(q);peak=max(peak,len(u.agents));assert peak<=bound
        vv,_,_=discharge(u,ids);assert same(contract(vv,pending),ref);assert len(u.agents)==len(ref.agents)+len(ids)+2*len(pending)
        if sep is None:
            cs=[c for c in components(u) if not c&(blocked|ids) and all(colors.get(a)=='R' for a in c) and any(set(q)<=c for q in u.active_pairs())]
            if cs:sep=i+1
        if not ids and not pending and completed is None:completed=i+1
    assert completed is not None and guard_steps==4*depth and same(u,ref)
    return dict(parent=r['parent'],branch=r['branch'],depth=depth,seed=seed,root=root,guard_ids=sorted(initial_ids),trace=trace,bound=bound,peak=peak,guard_steps=guard_steps,guard_completed=guard_end,first_tap=first_tap,detached_at=sep,detached_before_tap=sep is not None and sep<first_tap,completed_at=completed,output=u.state(),projection_checks=len(trace)+1)

def main():
    rows=[r for r in load('g144_conditional.json')['rows'] if r['kind'] is None];core=next(r for r in load('g136_cores.json')['rows'] if r['id']=='264');out=[]
    for i,r in enumerate(rows):
        for j in range(2):out.append(holdout(r,150000+i*2+j,core))
        print('holdout',i,r['parent'],r['branch'],out[-1]['detached_at'],flush=True)
    Path('g150_release.json').write_text(json.dumps(dict(rows=out),indent=2)+'\n');out=[]
    for i,r in enumerate(rows):
        for d in (1,4,12):
            out.append(native_guard(r,150500+i*3+d,d));print('guard',i,d,out[-1]['detached_before_tap'],out[-1]['completed_at'],flush=True)
    Path('g150_guarded.json').write_text(json.dumps(dict(rows=out),indent=2)+'\n')
if __name__=='__main__':main()
