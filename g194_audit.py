"""Independent forward suffix audit, screen trace replay and component recurrence."""
from g194_research import *

def independent_suffixes(z):
    T=ready(z['target']);tk=canon(T);root=ready(z['initial']);best,counts,st=forward(root,species(T),z['budget'],z['cap']);assert len(best)==z['states'] and st==z['forward'];expected=set();stats=Counter()
    for k,(s,t) in best.items():
        u=Universe.from_state(s);rem=z['budget']-len(t)
        if rem<1:continue
        for p in u.active_pairs():
            v=Universe.from_state(s);rule=v.rewrite(*p);stats['first_trials']+=1
            if rule in ('gamma-gamma','delta-delta') and canon(v)==tk:expected.add((k,1))
            if rem<2 or rule!='gamma-delta' or len(components(v))!=1:continue
            for q in v.active_pairs():
                w=Universe.from_state(v.state());r=w.rewrite(*q);stats['second_trials']+=1
                if r in ('gamma-gamma','delta-delta') and canon(w)==tk:expected.add((k,2))
    actual=set()
    for h in z['hits']:
        u=Universe.from_state(h['initial']);k=canon(u)
        for i,p in enumerate(h['trace']):
            if i==h['prefix']:k=canon(u)
            u.rewrite(*p)
        assert u.state()==h['final'] and canon(u)==tk
        assert len(h['trace'])<=z['budget'];actual.add((k,h['suffix']))
    assert expected==actual,(len(expected),len(actual))
    return dict(states=len(best),matching_prefix_suffix_pairs=len(actual),**stats)

def lineage_cert(s):
    u=ready(s);start=u.state();key=canon(u);old=set(u.agents);trace=[];rounds=[]
    for _ in range(12):
        ps=u.active_pairs()
        if not ps:break
        for p in ps:u.rewrite(*p);trace.append(list(p))
        rounds.append(len(trace))
        if len(components(u))!=1:break
        if canon(u)==key and not old&set(u.agents):
            return dict(initial=start,trace=trace,final=u.state(),rounds=rounds)
    return None

def audit(z):
    stats=Counter();lineages=[];suffixes=[]
    for i,r in enumerate(z['screen']):
        u=Universe.from_state(r['initial']);hist={canon(u):0};t=0
        for rnd in range(1,r['rounds']+1):
            ps=u.active_pairs();assert ps
            assert [list(p) for p in ps]==r['trace'][t:t+len(ps)]
            for p in ps:u.rewrite(*p);t+=1
            if len(u.agents)<=32:
                k=canon(u)
                if k in hist:assert r['status']=='cycle' and r['cycle']==[hist[k],rnd] and rnd==r['rounds']
                else:hist[k]=rnd
        assert t==len(r['trace']) and u.state()==r['final'];stats['screen_replays']+=1;stats['screen_interactions']+=t
        cs=components(u)
        if len(cs)==2 and r['status']=='cycle':
            certs=[lineage_cert(component(u,c).state()) for c in cs]
            if all(certs):
                stats['two_lineage_certificates']+=1;stats['renewing_components']+=2;stats['recurrence_steps']+=sum(len(c['trace']) for c in certs)
                # Continue both original components in their shared universe; no graph edits.
                v=Universe.from_state(u.state());old=set(v.agents);tr=[];outs=[]
                for ids,cert in zip(cs,certs):
                    _,current=lift(v,cert['initial'],ids,cert['trace'],tr);assert mapping(component(u,ids),component(v,current));outs.append(sorted(current))
                assert not old&set(v.agents) and canon(v)==canon(u) and len(components(v))==2
                stats['same_universe_steps']+=len(tr);lineages.append(dict(index=i,certificates=certs,combined_trace=tr,combined_final=v.state(),outputs=outs))
            else:stats['unverified_two_component_cycles']+=1
    for x in z['searches']+z['controls']:suffixes.append(independent_suffixes(x))
    return dict(stats=dict(stats),lineages=lineages,suffixes=suffixes)
if __name__=='__main__':
    a=audit(read('g194_evidence.json'));print(a['stats'],flush=True);print('suffix',sum((Counter(x) for x in a['suffixes']),Counter()),flush=True);open('g194_audit.json','w').write(json.dumps(a,separators=(',',':'))+'\n')
