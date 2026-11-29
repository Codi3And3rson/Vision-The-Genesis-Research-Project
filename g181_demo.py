"""Replay retained native certificates and continue both reconstructed branches in the same universe."""
import sys,json,collections
from g181_research import *
from g181_marker_search import run as marker_run

def replay(c):
    u=Universe.from_state(c['initial']);counts=collections.Counter()
    for p in c['trace']:counts[u.rewrite(*p)]+=1
    assert u.state()==c['final'] and counts==c['rules'];return u

def live_continue(u,item,outs):
    orig=Universe.from_state(item['root']);a=Universe.from_state(orig.state());order=canonical_order(orig);m=dict(zip(order,outs));assert verify_mapping(a,component(u,set(outs)),m)
    old=set(outs);others=set(u.agents)-old;other_state=component(u,others).state();lo=hi=len(m)
    for p in item['trace']:
        q=tuple(m[x] for x in p);sa=a.next_id;sb=u.next_id;assert a.rewrite(*p)==u.rewrite(*q)
        for x in p:m.pop(x)
        m.update(zip(range(sa,a.next_id),range(sb,u.next_id)));lo=min(lo,len(m));hi=max(hi,len(m))
        assert set(u.agents)==set(m.values())|others and verify_mapping(a,component(u,set(m.values())),m)
    assert not old&set(u.agents) and item['inherited_bounds'][0]<=lo<=hi<=item['inherited_bounds'][1]
    other_after=component(u,others).state();assert all(other_after[k]==other_state[k] for k in ('agents','wires'))
    return len(item['trace'])

def demo(full=False):
    data=read('g181_results.json');marker=read('g181_marker_search.json');items={x['label']:x for x in read('g174_daughters.json')['rows']};stats=collections.Counter()
    for row in data['rows']:
        if 'initial' not in row:continue
        u=replay(row);stats['routing_certificates']+=1;stats['routing_replay_steps']+=len(row['trace']);item=items[row['label']];orig=Universe.from_state(item['root']);order=canonical_order(orig)
        for _,outs,flags in row['contexts']:
            z,m=verify_outputs(u,orig,outs,row['mode']=='flags');stats['output_checks']+=1
            for a,x,y in flags:
                if orig.agents[order[outs.index(a)]]=='delta':assert u.wires[x,2]==(y,2)
                else:assert all(u.agents[u.wires[h,2][0]]=='epsilon' for h in (x,y))
        if row['mode']=='typed':
            for _,outs,_ in row['contexts']:
                stats['live_continuation_steps']+=live_continue(u,item,outs);stats['live_branches']+=1
            assert not free(u)
    for row in data['relay']['rows']:
        if 'initial' not in row:continue
        u=replay(row);assert not free(u) and not u.active_pairs();stats['relay_certificates']+=1;stats['relay_replay_steps']+=len(row['trace'])
        assert len({frozenset(rooted(u,a)[1]) for ss in row['sinks'] for a in ss})==4
    if full:assert norm(run())==data and norm(marker_run())==marker
    return dict(replay=dict(stats),routing=data['stats'],relay={k:v for k,v in data['relay'].items() if k!='rows'},marker_search=marker['stats'],full_regeneration=full,native_species_instantiation=False,controller_renewal=False,exact_reproduction=False)
if __name__=='__main__':print(json.dumps(demo('--full' in sys.argv),indent=2))
