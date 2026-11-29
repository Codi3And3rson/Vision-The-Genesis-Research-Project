"""Independent replay of inverse synthesis and finite weighted-core controls."""
from g110_weighted import *

def inverse_check():
    rs=read('g110_inverse.json')['rows'];old={canon(clone(r['initial'])) for r in rows()};new=[r for r in rs if canon(clone(r['initial'])) not in old];c=Counter();
    for r in rs:
        u=clone(r['initial']);v=clone(u)
        for p in r['pairs']:v,n=check(v,tuple(p));c['inverse_rewrites']+=1
        assert canon(v)==canon(clone(r['terminal']));assert len(r['pairs'])==1+2*r['j'];assert identity(v)==identity(u);c['inverse_records']+=1
    for r in read('g110_inverse_classify.json')['rows']:
        v=clone(r['initial']);f,_=passive(v);w=project(v,f)
        for p in r['pairs']:
            v,n=check(v,tuple(p));w.rewrite(*p);c['classification_rewrites']+=1
        assert canon(v)==canon(clone(r['terminal']));assert canon(w)==canon(project(v,f))
        if r['status']=='terminal':assert not v.active_pairs()
        else:
            assert r['status']=='flow_growth';cy=mixed_cycle(v);assert cy
            for _ in range(8):cy,p=cycle_step(v,cy);w.rewrite(*p);c['growth_rewrites']+=1
            assert canon(w)==canon(project(v,f))
        c[r['status']]+=1
    assert len(new)==c['terminal']+c['flow_growth'];c['new_distinct']=len(new)
    assert plain(classify(new))==read('g110_inverse_classify.json');assert plain(closure(new,'neutral'))==read('g110_inverse_neutral.json')
    for r in read('g110_weighted_small.json')['rows']:
        if r['result']['status']=='core_budget':assert mixed_cycle(clone(r['initial']));c['small_budget_growth_certified']+=1
    return dict(c)

def plain(x):
    import json
    return json.loads(json.dumps(x))
if __name__=='__main__':
    r=inverse_check();write('g110_supplement.json',r);print(r,flush=True)
