"""Replay certificates without executing search or modifying the kernel."""
from g163_research import *

def demo():
    z=load('g163_controls.json');stats=collections.Counter();groups=[]
    for r in z['rows']:
        P=clone(r['root']);v,obs=observe(P,r['trace']);assert v.state()==r['final'] and obs==r['observed'];F=set(r['daughter_ids']);assert F in components(v);D=sub(v,F);R=sub(v,set(v.agents)-F);t=clone(r['daughter_reference']);assert verify_mapping(t,D,{int(a):b for a,b in r['daughter_mapping'].items()});assert set(r['scaffold'])<=set(R.agents)
        assert len(R.agents)==len(P.agents) and collections.Counter(R.agents.values())==collections.Counter(P.agents.values());assert potential3(R)==potential3(P);assert inactive(R)==inactive(P)==r['parent_inactive']==r['remainder_inactive'];assert mapping(P,R) is None
        assert len(F&set(P.agents))==r['old_daughter'] and len(F-set(P.agents))==r['new_daughter'];assert [len(blocks(x)) for x in (P,D,R)]==[r['parent_blocks'],r['daughter_blocks'],r['remainder_blocks']]
        assert r['required_newborn']==max(0,obs['rules']['gamma-delta']-len(blocks(P))-len(blocks(D)))>obs['newborn_consumed']
        w=clone(P)
        for p in r['trace'][:r['prefix']]:w.rewrite(*p);assert len(components(w))==1
        w,post=observe(D,r['continuation']);assert w.state()==r['continuation_final'] and not F&set(w.agents);assert all(12<=h[0]<=52 for h in post['history'])
        stats.update(roots=1,events=len(r['trace']),continuation_steps=len(r['continuation']),mixed_age=int(r['new_daughter']>0),newborn_consuming=int(obs['newborn_consumed']>0),inactive_restored=1,returns=0)
        if r['seed']%10==0:groups.append({k:r[k] for k in ('k','prefix','old_daughter','new_daughter','parent_inactive','remainder_inactive','parent_blocks','daughter_blocks','remainder_blocks','required_newborn')})
    assert dict(stats)==z['totals'];rep=load('g163_repair.json');total=collections.Counter();examples=0
    for s in rep['rows']:
        total.update(s['stats']);r=z['rows'][s['index']];P=clone(r['root']);v=clone(r['final']);R=sub(v,set(v.agents)-set(r['daughter_ids']));assert len(blocks(R))-len(blocks(P))>11
        for e in s['examples']:
            w,o=observe(R,e['trace']);K=e['K'];assert w.state()==e['final'];assert len(e['trace'])==4*K and o['rules']=={'gamma-delta':2*K,'gamma-gamma':K,'delta-delta':K};assert sum(o['gains'])==0;assert bool(mapping(P,w))==e['returning'];examples+=1
    assert dict(total)==rep['totals'];return dict(controls=dict(stats),groups=groups,repair_search=dict(total),repair_examples_replayed=examples,returning_constructor=False)
if __name__=='__main__':print(json.dumps(demo(),indent=2))
