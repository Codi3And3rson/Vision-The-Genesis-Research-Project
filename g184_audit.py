"""Resource ledgers, small fair-schedule audit, and native certificate replay."""
from g184_research import *
from g183_research import audit

def species(state):return collections.Counter(s for _,s in state['agents'])
def ledger(rules):
    M=rules['gamma-delta'];G=rules['gamma-gamma'];D=rules['delta-delta'];E=rules['epsilon-epsilon'];X=rules['gamma-epsilon'];Y=rules['delta-epsilon']
    return {'gamma':M-2*G-X,'delta':M-2*D-Y,'epsilon':X+Y-2*E}
def check_ledger(initial,final,rules):
    a,b=species(initial),species(final);d=ledger(rules)
    assert all(b[s]-a[s]==d[s] for s in ARITY);assert len(final['agents'])-len(initial['agents'])==sum(d.values())
    assert sum(d.values())==2*(rules['gamma-delta']-rules['gamma-gamma']-rules['delta-delta']-rules['epsilon-epsilon'])

def exact_codec_ledger(n,kinds,copy):
    d,e=kinds['delta'],kinds['epsilon']
    c=collections.Counter({'gamma-delta':2*n,'gamma-gamma':15*n-1,'delta-delta':2*n,'gamma-epsilon':2*n+d+e,'delta-epsilon':2*n-d,'epsilon-epsilon':9*n})
    if copy:c.update({'gamma-delta':13*n-1,'delta-delta':13*n//2})
    return c

def replay(row,inner=None,continuation=None):
    u=Universe.from_state(row['initial']);counts=collections.Counter();orig=Universe.from_state(row['original']);start=set(u.agents)
    for i,p in enumerate(row['trace'],1):
        counts[u.rewrite(*p)]+=1
        if i==row['construct_steps']:
            assert counts==exact_codec_ledger(row['n'],species(row['original']),row['copy']);check_ledger(row['initial'],u.state(),counts);assert u.state()==row['first_final'];assert verify_mapping(orig,component(u,set(row['output'])),dict(zip(canonical_order(orig),row['output'])))
            assert not start&set(row['output']);assert not free(u)
            if row['archive']:
                q,_,_=quote3(orig);a=min(set(row['archive'])&start);assert mapping(q,component(u,set(row['archive'])-{a}));assert not component(u,set(row['archive'])).active_pairs()
    assert u.state()==row['final'] and dict(counts)==row['rules'];check_ledger(row['initial'],row['final'],counts)
    if inner:
        target=Universe.from_state(inner['original']);assert len(row['stage']['outputs'])==len(inner['outputs']);assert row['stage']['all_output_agents_newborn']
        for out in row['stage']['outputs']:assert verify_mapping(target,component(u,set(out)),dict(zip(canonical_order(target),out)))
        archive=set(row['stage']['inner_archive']);assert not component(u,archive).active_pairs();assert set(u.agents)==archive|set(sum(row['stage']['outputs'],[]))
    if continuation:
        for p in continuation['continuation']:u.rewrite(*p)
        assert u.state()==continuation['continuation_final'];assert mapping(target,component(u,set(u.agents)-archive))
    return len(row['trace'])+(len(continuation['continuation']) if continuation else 0)

def fair_audit():
    rows=read('g184_results.json')['rows'];zs=[]
    for i in (2,5,8,11,14):
        r=rows[i];ref=dict(r,outputs=[r['output']],archive_ids=r['archive'])
        for j,p in enumerate(('forward','reverse','shuffle')):
            z=audit(ref,p,184500+3*i+j);z['index']=i;zs.append(z)
    return zs

def replay_two():
    z=read('g184_two.json');r=z['outer'];steps=replay(r,z['reference']);u=Universe.from_state(r['final']);target=Universe.from_state(z['reference']['original']);archive=set(r['stage']['inner_archive']);all_final=set(archive)
    for out,c in zip(r['stage']['outputs'],z['continuations']):
        live=set(out);start=set(live);assert c['cycles']==32 and len(c['trace'])==128;bounds=[len(live),len(live)]
        for i,p in enumerate(c['trace'],1):
            assert set(p)<=live;at=u.next_id;u.rewrite(*p);live.difference_update(p);live.update(range(at,u.next_id));bounds=[min(bounds[0],len(live)),max(bounds[1],len(live))]
            if i%4==0:assert mapping(target,component(u,live)) and not start&live;start=set(live)
        assert sorted(live)==c['final_ids'] and bounds==c['bounds'];all_final.update(live);steps+=len(c['trace'])
    assert u.state()==z['continuation_final'] and set(u.agents)==all_final;return steps

def demo():
    z=read('g184_results.json');r=read('g184_renew.json');steps=sum(replay(x) for x in z['rows'])+sum(replay(x['outer'],x['reference']) for x in z['nested'])+replay(r['outer'],r['reference'],r)
    fair=read('g184_fair.json');assert norm(fair_audit())==fair;steps+=replay_two()
    return dict(codec_trials=len(z['rows']),codec_agents=sum(x['n'] for x in z['rows']),codec_epsilon=sum(x['epsilon'] for x in z['rows']),codec_steps=sum(x['construct_steps'] for x in z['rows']),native_machine_trials=len(z['nested'])+2,machine_agents=sum(x['outer']['n'] for x in z['nested'])+r['outer']['n']+244,machine_outputs=sum(len(x['outer']['stage']['outputs']) for x in z['nested'])+3,replay_steps=steps,renewing_cycles=r['cycles']+64,renewing_steps=len(r['continuation'])+256,fair_trials=len(fair),fair_steps=sum(x['steps'] for x in fair),fair_residual=sum(x['residual'] for x in fair),resource_cycle=False,exact_reproduction=False)
if __name__=='__main__':
    import sys
    if '--two' in sys.argv:print(json.dumps(dict(two_replay_steps=replay_two()),indent=2))
    elif '--fair' in sys.argv:open('g184_fair.json','w').write(json.dumps(fair_audit(),separators=(',',':'))+'\n')
    else:print(json.dumps(demo(),indent=2))
