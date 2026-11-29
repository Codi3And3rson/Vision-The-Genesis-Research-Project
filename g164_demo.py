"""Portable standard-library replay of G-164 controls and inverse certificates."""
from g164_inverse import *
from g164_search import stitch

def demo():
    z=load('g164_controls.json');stats=collections.Counter();audit=collections.Counter();states,tr=phase_states();audit.update(inverse_audit(clone(states[0]),tr));stitched=0;inactive_count=0
    d,_=phase_data()
    for r in z['rows']:
        P=clone(r['root']);v,obs,hist=motif_stats(P,r['trace']);assert v.state()==r['final'] and obs==r['stats'] and hist==r['hist'];F=set(r['daughter_ids']);assert F in components(v);D=sub(v,F);R=sub(v,set(v.agents)-F);assert mapping(d,D) and len(components(R))==1
        assert collections.Counter(P.agents.values())==collections.Counter(R.agents.values()) and phi(P)==phi(R);assert [len(blocks(w)) for w in (P,R,D)]==[r['parent_blocks'],r['remainder_blocks'],r['daughter_blocks']]
        assert bool(mapping(P,R))==r['returning']==False;assert obs['destroyed']<obs['mixed']-len(blocks(D));assert r['inactive_initial']==inactive(P) and r['inactive_final']==inactive(R);inactive_count+=inactive(P)==inactive(R)
        w=clone(P);prefixes=[w.state()];
        for pair in r['trace']:
            w.rewrite(*pair);prefixes.append(w.state())
            if len(prefixes)<=5:assert len(components(w))==1
        # Independently synthesize three inverse candidates from the true endpoint
        # states, then stitch them onto a native forward prefix with remapped IDs.
        log=[]
        for j in range(len(r['trace'])-1,len(r['trace'])-4,-1):
            a,b=r['trace'][j];u=clone(prefixes[j]);t=clone(prefixes[j+1]);sp=u.agents[a]
            if sp!=u.agents[b]:
                square=next(q for q in blocks(t) if set(q)==set(range(u.next_id,t.next_id)));x,p=inverse_mixed(t,square)
            else:
                e=(u.wires[a,1],u.wires[b,2 if sp=='gamma' else 1]);f=(u.wires[a,2],u.wires[b,1 if sp=='gamma' else 2]);x,p=inverse_ann(t,sp,e,f)
            assert canon(x)==canon(u);log.append((x.state(),p,t.state()))
        w,tail=stitch(clone(prefixes[-4]),log);assert len(tail)==3 and canon(w)==canon(v);stitched+=1
        w,cont,_=motif_stats(D,r['continuation']);assert w.state()==r['continuation_final'] and not F&set(w.agents);assert all(12<=h[0]<=52 for h in _)
        stats.update(obs);audit.update(inverse_audit(P,r['trace']))
    assert dict(stats)==z['totals'] and dict(audit)==z['inverse_audit']
    inv=load('g164_inverse.json');assert audit_small()==inv['local'];assert json.loads(json.dumps(bridge_audit()))==inv['bridges']
    s=load('g164_search.json');f=collections.Counter();b=collections.Counter();full=0
    for r in s['rows']:
        f.update(r['forward']['stats']);b.update(r['backward']);full+=r['forward']['max_depth']==17+4*r['K']
        assert r['backward']['native_inverse_checks']==r['backward']['inverse_trials'];assert not r['forward']['hits'] and not r['forward']['meetings']
    return dict(controls=dict(roots=len(z['rows']),**stats,continuation_steps=sum(len(r['continuation']) for r in z['rows']),inactive_count_restored=inactive_count,exact_returns=0),inverse_trace_audit=dict(audit),local_inverse_audit=inv['local']['stats'],bridge_counts=inv['bridges']['totals'],successful_inverse_suffix_stitches=stitched,search=dict(cases=len(s['rows']),full_depth_cases=full,forward=dict(f),backward=dict(b),returning_constructor=False))
if __name__=='__main__':print(json.dumps(demo(),indent=2))
