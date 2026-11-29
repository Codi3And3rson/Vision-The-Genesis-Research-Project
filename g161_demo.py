"""Portable replay of both positive-control ledgers and lower-cost phase."""
from g161_search import *

def replay_controls():
    z=load('g161_controls.json');stats=collections.Counter();examples=[]
    for r in z['rows']:
        root=clone(r['root']);D=clone(r['donor']);O=set(D.agents);endpoints=[]
        for t in r['trials']:
            u=clone(root);start=potential3(u);peak=len(u.agents);rules=collections.Counter();gs=[]
            for p in t['trace']:
                before=potential3(u);rules[u.rewrite(*p)]+=1;gain=(potential3(u)-before)//3;gs.append(gain);peak=max(peak,len(u.agents));stats['construction_steps']+=1
            assert u.state()==t['final'] and gs==t['gains'] and peak==t['peak'];assert potential3(u)-start==54;assert rules=={'gamma-delta':12+2*r['defects'],'gamma-gamma':2+r['defects'],'delta-delta':4+r['defects']}
            assert gs.count(-3)==r['defects'] and gs.count(-7)==0;assert set(O) in components(u);assert mapping(D,sub(u,O));rem=sub(u,set(u.agents)-O);assert len(rem.agents)==len(root.agents) and mapping(root,rem) is None
            assert collections.Counter(rem.agents.values())==collections.Counter(root.agents.values());endpoints.append(canon(u));stats['trials']+=1
        assert all(x==endpoints[0] for x in endpoints)
        v=clone(D);v.capacity=10000;v.fuel=1000000
        for p in r['continuation']:v.rewrite(*p);assert 12<=len(v.agents)<=52;stats['continuation_steps']+=1
        assert v.state()==r['continuation_final'] and not O&set(v.agents);stats['roots']+=1
        if len(examples)==0 or examples[-1]['defects']!=r['defects']:
            t=r['trials'][0];examples.append(dict(defects=r['defects'],initial=len(root.agents),events=len(t['trace']),peak=t['peak'],daughter_separation=t['separation_step'],remaining=len(root.agents),daughter=12,exact_return=False))
    return dict(stats=dict(stats),examples=examples)

def demo():
    r=load('g161_verify.json')['phase'];u=clone(r['root']);root=clone(u);start=phi(u);phases=[]
    for i,p in enumerate(r['trace'],1):
        u.rewrite(*p)
        if i in (r['min_length'],r['phase_end']):phases.append(dict(step=i,population=len(u.agents),potential=phi(u)))
    assert u.state()==r['return_state'] and mapping(root,u);assert phases==[dict(step=20,population=12,potential=18),dict(step=31,population=14,potential=17)]
    return dict(phase_reconvergence=dict(phases=phases,completion=r['completion_length'],total=len(r['trace']),original_periods=r['return_periods'],certified_range=[12,52]),ledger_controls=replay_controls(),returning_constructor=False)
if __name__=='__main__':print(json.dumps(demo(),indent=2))
