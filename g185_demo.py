"""Replay exact native certificates and reproduce finite closure decisions."""
from g185_closure import *

def replay_fanout(row,inner=None):
    u=Universe.from_state(row['initial']);orig=Universe.from_state(row['original']);q,qr,order=quote3(orig);n=row['n'];k=row['copies'];counts=collections.Counter();initial=set(u.agents);assert len(q.agents)==row['quote_agents']==13*n-1
    assert len(initial)==(36*k+13)*n-2 and row['literal_initial']==k*(49*n-2)
    assert row['copy_steps']==(k-1)*(39*n//2-1);assert row['construct_steps']==row['copy_steps']+k*(32*n+row['epsilon']-1)
    assert len(row['machines'])==k;live=set();cycles=0
    for i,p in enumerate(row['trace'],1):
        previous=u.next_id;counts[u.rewrite(*p)]+=1
        if i==row['construct_steps']:
            assert u.state()==row['machine_final'];assert set(u.agents)==set(sum(row['machines'],[])) and not initial&set(u.agents)
            for m in row['machines']:assert verify_mapping(orig,component(u,set(m)),dict(zip(order,m)))
        if i==row['operation_steps']:
            assert u.state()==row['operation_final']
            if inner:
                target=Universe.from_state(inner['original']);assert set(u.agents)==set(row['archives'])|set(sum(row['inner_outputs'],[]));assert len(row['inner_outputs'])==k
                for out in row['inner_outputs']:assert verify_mapping(target,component(u,set(out)),dict(zip(canonical_order(target),out)))
                assert not set(sum(row['inner_outputs'],[]))&set(sum(row['machines'],[]))
                live=set(row['inner_outputs'][0]);which=0;old=set(live);j=0
            continue
        if inner and i>row['operation_steps']:
            assert set(p)<=live;live.difference_update(p);live.update(range(previous,u.next_id));j+=1
            if j%4==0:assert mapping(target,component(u,live)) and not old&live;old=set(live);cycles+=1
            if j==row['continuations'][which]['steps']:
                assert sorted(live)==row['continuations'][which]['final_ids'];which+=1;j=0
                if which<k:live=set(row['inner_outputs'][which]);old=set(live)
    assert u.state()==row['final'] and dict(counts)==row['rules'];check_ledger(row['initial'],row['final'],counts);assert not free(u)
    if inner:assert cycles==sum(x['cycles'] for x in row['continuations'])
    return len(row['trace'])

def replay_emit(row):
    P=Universe.from_state(row['initial']);u=Universe.from_state(row['initial']);rules=collections.Counter();waste=set();old=set(P.agents)
    for i,p in enumerate(row['trace'],1):
        rules[u.rewrite(*p)]+=1
        if i<=row['emission_steps'] and i%3==0:
            pair=row['waste'][i//3-1];waste.update(pair);live=set(u.agents)-waste;assert mapping(P,component(u,live)) and not old&live;old=live
            assert tuple(pair) in u.active_pairs() and all(u.agents[a]=='epsilon' for a in pair)
        if i==row['emission_steps']:assert u.state()==row['emitted']
    assert u.state()==row['final'] and mapping(P,u) and dict(rules)==row['rules'];return len(row['trace'])

def screen_replay():
    z=read('g185_screen.json');raw,roots=small_roots();assert raw==z['raw_connected'] and len(roots)==z['exhaustive_roots']
    for root,row in zip(roots,z['rows']):assert root.state()==row['initial']
    for row in z['rows']:assert closure_screen(Universe.from_state(row['initial']))==row
    return sum(len(r['trace']) for r in z['rows'])

def closure_replay():
    z=read('g185_closure.json');s=read('g185_screen.json');D=Universe.from_state(z['target']);total=0
    for row,ref in zip(s['rows'],z['exhaustive']):
        x=exhaustive(Universe.from_state(row['initial']),D);assert x==ref;total+=x['stats'].get('native_trials',0)
    for r in read('g185_fragments.json'):
        u=Universe.from_state(s['rows'][r['root']]['initial'])
        for p in r['trace']:u.rewrite(*p)
        assert u.state()==r['final'];P=Universe.from_state(s['rows'][r['root']]['initial']);assert any(mapping(P,component(u,ids)) for ids in components(u))
        for other in r['other']:
            v=Universe.from_state(other['initial']);assert not v.active_pairs() or other['trace']
            for p in other['trace']:v.rewrite(*p)
            assert v.state()==other['final'] and not v.agents
    return total

def demo(machine=False):
    s=read('g185_small.json')['rows'];z=read('g185_closure.json');r=read('g185_screen.json');stats=dict(small_trials=len(s),small_outputs=sum(x['copies'] for x in s),small_replay=sum(replay_fanout(x) for x in s),screen_roots=len(r['rows']),screen_replay=screen_replay(),emission_cycles=sum(x['cycles'] for x in z['emitters']),emitter_replay=sum(replay_emit(x) for x in z['emitters']),bfs_native_trials=closure_replay(),persistent_reproduction=False)
    if machine:
        m=read('g185_machine.json');stats['machine_replay']=replay_fanout(m['row'],m['reference']);stats['machine_outputs']=len(m['row']['inner_outputs'])
    return stats
if __name__=='__main__':
    import sys
    print(json.dumps(demo('--machine' in sys.argv),indent=2))
