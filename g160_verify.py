"""Independent native replay, bypass and bounded continuation checks."""
from g160_closure import *

def replay():
    d=clone(load('g136_cores.json')['rows'][2]['min_state']);cores={r['id']:r for r in load('g136_cores.json')['rows']};c=collections.Counter()
    for r in load('g160_closure.json')['rows']:
        u=clone(r['root']);orig=set(u.agents);O=set(r['old_donor_ids']);N=set(r['fresh_donor_ids'])
        for j,p in enumerate(r['trace'],1):
            before=potential3(u);u.rewrite(*p);assert potential3(u)-before==3*r['potential_steps'][j-1];c['construction_events']+=1
            if j==r['release_step']:assert mapping(d,sub(u,O)) and O in components(u)
        assert u.state()==r['final'];assert len(N&orig)==r['older_fresh'];R=sub(u,set(u.agents)-O);assert verify_mapping(clone(r['target']),R,{int(a):b for a,b in r['target_mapping'].items()});fresh=sub(R,N)
        dm={int(a):b for a,b in r['fresh_mapping'].items()};miss=[]
        for a,b in wires(d):
            p,q=(dm[a[0]],a[1]),(dm[b[0]],b[1]);
            if fresh.wires.get(p)!=q:fresh.connect(p,q);miss.append((p,q))
        assert len(miss)==r['cuts'] and verify_mapping(d,fresh,dm);assert verify_mapping(clone(r['shell']),bypass(R,N,fresh),{int(a):b for a,b in r['shell_map'].items()});c['bypass_checks']+=1
        v=sub(u,O)
        for p in r['post']:v.rewrite(*p);assert 12<=len(v.agents)<=52;c['continuation_events']+=1
        c['open_trials']+=1
    for r in load('g160_successor.json')['rows']:
        u=clone(r['root']);old=set(u.agents);O=set(r['older_donor_ids']);D=set(r['new_donor_ids']);G=set(r['new_release_ids']);S=set(r['shell_ids'])
        for j,p in enumerate(r['trace'],1):
            before=potential3(u);u.rewrite(*p);assert potential3(u)-before==3*r['potential_steps'][j-1];c['construction_events']+=1
            if j==r['first_release']:assert O in components(u) and mapping(d,sub(u,O))
            if j==r['assembly_step']:assert u.state()==r['assembled'] and G<=set(u.agents) and not G&old and len(D&old)==r['older_fresh'];assert all(set(p)<=G for p in r['trace'][j:]);c['new_machinery_checks']+=1
        assert u.state()==r['final'];assert {frozenset(x) for x in components(u)}=={frozenset(x) for x in (O,D,S)};assert mapping(d,sub(u,O)) and mapping(d,sub(u,D)) and mapping(clone(cores[r['core']]['min_state']),sub(u,S));assert not G&set(u.agents)
        for p in r['continuations']:
            ids=set(p['ids']);v=sub(u,ids);lo,hi=(12,52) if ids!=S else (cores[r['core']]['minimum'],cores[r['core']]['maximum']);turn=None
            for j,q in enumerate(p['trace'],1):
                v.rewrite(*q);assert lo<=len(v.agents)<=hi;c['continuation_events']+=1
                if turn is None and not ids&set(v.agents):turn=j
            assert turn==p['turnover']
        c['second_stage_trials']+=1
    for r in load('g160_saturation.json')['controls']['rows']:
        u=clone(r['root']);a=potential3(u);u.rewrite(*r['trace'][0]);assert u.state()==r['final'] and potential3(u)==a+3;c['saturated_controls']+=1
    # Exact trace check on all previous minimum-ledger controls.
    for r in load('g159_ledger_controls.json')['rows']:
        u=clone(r['root']);start=potential3(u);loss=0
        for p in r['trace']:
            a=potential3(u);u.rewrite(*p);dv=(potential3(u)-a)//3;assert dv in (-7,-3,1);loss+=1-dv;c['prior_ledger_events']+=1
        assert potential3(u)-start==3*(10-loss) and potential3(u)-start<potential3(d);c['prior_ledger_excluded']+=1
    return dict(c)

def independent_embed():
    d=clone(load('g136_cores.json')['rows'][2]['min_state']);E=wires(d);ps=[];A=min(a for a,s in d.agents.items() if s=='delta')
    # Different fixed anchor and raw port traversal; no compiled scan code.
    for k in range(1,5):
        for es in itertools.combinations(E,k):
            v=clone(d)
            for e in es:cut(v,*e)
            if len(components(v))!=1:continue
            ps.append((k,es,{a:tuple(v.wires.get((a,i)) for i in range(3)) for a in v.agents}))
    checks=collections.Counter();hits=0
    for r in load('g159_ledger_controls.json')['rows']:
        u=clone(r['bypass_final']);ws=u.wires;ags=u.agents;anchors=[a for a,s in ags.items() if s=='delta']
        for k,es,adj in ps:
            for b in anchors:
                checks[k]+=1;m={A:b};used={b};pending=[A];ok=True
                while pending and ok:
                    a=pending.pop();q=m[a]
                    for i,p in enumerate(adj[a]):
                        if p is None:continue
                        x,j=p;e=ws.get((q,i))
                        if e is None or e[1]!=j or ags[e[0]]!=d.agents[x]:ok=False;break
                        z=e[0]
                        if x in m:
                            if m[x]!=z:ok=False;break
                        elif z in used:ok=False;break
                        else:m[x]=z;used.add(z);pending.append(x)
                if ok and all(ws.get((m[x],i),(None,None))[0] not in used and (m[x],i) in ws for e in es for x,i in e):hits+=1
    assert not hits
    return dict(checks=dict(checks),hits=hits,patterns=len(ps))
if __name__=='__main__':
    z=dict(replay=replay(),embed=independent_embed());save('g160_verify.json',z);print(z,flush=True)
