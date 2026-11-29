"""Restricted normal-phase controls and independent full-native replay."""
from g118_cycle import *
from g112_macro import closure
from g108_paths import profile

def experiment():
    rows=[];c=Counter()
    for r in read('g118_closures.json')['rows']:
        u=clone(r['initial'])
        for mode in (True,False):
            q=closure(u,mode,cap=len(u.agents)+8,limit=96);label='mixed' if mode else 'ann'
            c['searches']+=1;c[label+'_'+q['status']]+=1
            for key in ('expanded','options','retained','native_steps'):c[key]+=q['stats'].get(key,0)
            rows.append(dict(initial=u.state(),mixed_normal=mode,result=q))
        # Independent exact mixed normalization count, from the initial graph.
        s=profile(u)[0];v=clone(u);steps=0
        if s['steps']<=128 and s['peak']<=128:
            while mixed_pairs(v):v.rewrite(*mixed_pairs(v)[0]);steps+=1;assert not mixed_cycle(v)
            assert steps==s['steps'] and len(v.agents)==s['peak'];c['exact_mixed_counts']+=1;c['mixed_steps']+=steps
        else:c['mixed_budget']+=1
    return dict(stats=dict(c),rows=rows)

def replay():
    c=Counter();example=None
    for r in read('g118_survey.json')['rows']:
        v=clone(r['initial']);a=r['path'];birth=set();c['roots']+=1;ever_shed=False;peak=len(v.agents)
        for c0,p in enumerate(a['trace']):
            ps=set(v.active_pairs());before=set(v.agents);assert not mixed_cycle(v);rule=v.rewrite(*p);c['rewrites']+=1;peak=max(peak,len(v.agents));new=set(v.active_pairs())-(ps-{tuple(p)});ever_shed|=bool(passive(v)[0]);
            if rule!='gamma-delta' and new and set(p)<=birth:
                c['newborn_gate_release']+=1;c['zero_passive_newborn_release']+=not ever_shed;c['cycle_free_newborn_release']+=not mixed_cycle(v);c['zero_passive_cycle_free_newborn_release']+=not ever_shed and not mixed_cycle(v)
                if not ever_shed and not mixed_cycle(v) and example is None:example=dict(initial=r['initial'],trace=a['trace'][:c0+1],gate=p,released=sorted(new),state=v.state())
            birth.update(set(v.agents)-before)
        t=clone(a['terminal']);assert (v.agents,v.wires,v.tick,v.next_id)==(t.agents,t.wires,t.tick,t.next_id) and peak==a['peak'];c[a['status']]+=1
        if a['status']=='terminal':assert not v.active_pairs()
        elif a['status']=='growth':
            cy=mixed_cycle(v);assert cy;n=len(v.agents)
            for p in a['growth_steps']:
                assert tuple(p) in v.active_pairs();v.rewrite(*p);assert mixed_cycle(v);c['growth_rewrites']+=1
            assert len(v.agents)==n+16
        else:raise AssertionError('unresolved survey root')
    return dict(stats=dict(c),example=example)
if __name__=='__main__':
    import sys
    name=sys.argv[1];r=globals()[name]();write('g118_'+name+'.json',r);print(r['stats'])
