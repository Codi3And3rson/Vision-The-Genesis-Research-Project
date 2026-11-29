"""G-030: causal tests for coupling native binary decoding to successor release.

Readout-relative taps can introduce a release dependency on the G-027 packet
path. The bounded experiments specifically distinguish packet-path dependence
from *decoded output* dependence. No new native rules are introduced.
"""
from __future__ import annotations

import argparse
import itertools
import json
import random
from collections import Counter
from pathlib import Path

from genesis_kernel import ARITY, Universe, digest
from g016_port import token
from g019_invariants import port_class
from g028_handoff import retained
from g029_release import DOCK, OUTSIDE, SYMBOLS, available_dock, drain, positions_state
from g029_release import construct as construct_original

HERE=Path(__file__).resolve().parent
# Two reproducible examples found by the bounded tap-pair survey.
TAP_EXAMPLES={0:((6,1),(9,1)),2:((6,1),(11,1))}
SELECTED_INDEX=2


def sever(u, port):
    """Remove one existing wire (initial-design alteration or explicit ablation)."""
    other=u.wires.pop(port, None)
    if other is not None:
        assert u.wires.pop(other)==port
    return other


def build(candidate, taps, *, relabel_seed=None):
    """Compose a prewired cap latch with the original binary decoder.

    Release-cap principal wires formerly attached to the independent carrier
    are routed to two decoder auxiliary positions, replacing any prior wires.
    This is a NEW PREBUILT GRAPH, not a modification after input observation.
    """
    u,locations,roles=construct_original(candidate)
    assert all(x[1] in (1,2) for x in taps)
    assert taps[0]!=taps[1]
    for cap in ('cap_a','cap_b'):
        sever(u,(roles[cap],0))
    for cap,tap in zip(('cap_a','cap_b'),taps):
        sever(u,tap)
        u.connect((roles[cap],0),tap)
    if relabel_seed is not None:
        old=sorted(u.agents);new=old[:]
        random.Random(relabel_seed).shuffle(new)
        mapping=dict(zip(old,new))
        v=Universe(capacity=u.capacity,fuel=u.fuel,next_id=u.next_id,tick=u.tick)
        v.agents={mapping[n]:s for n,s in u.agents.items()}
        for a,b in u.wires.items():
            if a<b:v.connect((mapping[a[0]],a[1]),(mapping[b[0]],b[1]))
        u=v
        locations={mapping[n]:p for n,p in locations.items()}
        roles={k:(mapping[n] if n is not None else None) for k,n in roles.items()}
    u.validate()
    assert not u.active_pairs()
    assert available_dock(u,locations)==[roles['head']]
    assert (roles['next_gate'],0) in u.wires
    return u,locations,roles


def arm(candidate, taps, symbol, *,contact=True,cut=None,trace=False,
        scheduler='min',schedule_seed=0,relabel_seed=None):
    if symbol not in SYMBOLS:raise ValueError('Unknown input symbol')
    if scheduler not in ('min','max','random'):raise ValueError('Unknown rewrite scheduler')
    if cut not in (None,'delivery','receiver','latch_a','latch_b'):
        raise ValueError('Unknown causal ablation')
    u,locations,roles=build(candidate,taps,relabel_seed=relabel_seed)
    r,p=roles['receiver'],roles['payload'];head=roles['head'];carrier=roles['carrier']
    n,a,b=roles['next_gate'],roles['cap_a'],roles['cap_b']
    if cut:
        ablation={'delivery':(carrier,1),'receiver':(r,1),
                  'latch_a':(a,0),'latch_b':(b,0)}[cut]
        assert sever(u,ablation) is not None
    initial=u.state();initial_locations=positions_state(locations)
    before=token(u,(r,1))
    u.agents[p]=symbol  # Externally prepared binary payload, not a native rewrite
    prepared=u.state()
    if contact:
        assert available_dock(u,locations)==[head]
        locations[carrier]=DOCK
        u.connect((carrier,0),(head,0))
    attached=u.state();attached_locations=positions_state(locations)
    assert token(u,(r,1))==before,'Host cannot edit receiver by making input contact'
    assert (n,0) in u.wires,'Host cannot release successor'
    events=[]
    rules=drain(u,locations,r,scheduler=scheduler,schedule_seed=schedule_seed,
                trace=trace,events=events,phase='g030') if contact else []
    after=token(u,(r,1))
    released=n in u.agents and (n,0) not in u.wires
    result={'input':symbol,'contact':contact,'cut':cut,'taps':[list(t) for t in taps],
        'before':before,'after':after,'changed':before!=after,
        'receiver_survives':r in u.agents,
        'receiver_mutable':r in u.agents and port_class(u,r,1)=='mutable_auxiliary',
        'successor_survives':n in u.agents,
        'released':released,'unique_successor_dock':available_dock(u,locations)==[n],
        'caps_both_consumed':a not in u.agents and b not in u.agents,
        'rules':rules,'native_rewrites':len(rules),'quiescent':not u.active_pairs(),
        'initial_hash':digest(initial),'prepared_hash':digest(prepared),
        'attached_hash':digest(attached),'final_hash':digest(u.state()),'roles':roles}
    if trace:
        result.update({'initial_state':initial,'initial_locations':initial_locations,
                       'prepared_state':prepared,'attached_state':attached,
                       'attached_locations':attached_locations,'final_state':u.state(),
                       'final_locations':positions_state(locations),'events':events})
    return result


def qualifies_readout(x,y):
    return (all(v['changed'] and v['receiver_survives'] and v['receiver_mutable'] for v in (x,y))
            and x['after']!=y['after'])


def tap_survey():
    """Exhaustive within six retained decoder graphs and two auxiliary cap taps."""
    counts=Counter();examples=[]
    for i,c in enumerate(retained()):
        u=Universe.from_state(c['initial_state'])
        ports=[(n,j) for n,s in u.agents.items() for j in range(1,ARITY[s]+1)
               if (n,j)!=(c['roles']['receiver'],1)]
        for taps in itertools.combinations(ports,2):
            counts['designs']+=1
            ga=arm(c,taps,'gamma');de=arm(c,taps,'delta')
            if qualifies_readout(ga,de):
                counts['distinct_mutable_decodes']+=1
                if ga['released']!=de['released']:
                    counts['branch_selective_releases']+=1
                    examples.append({'candidate':i,'taps':[list(x) for x in taps],
                                     'gamma_releases':ga['released'],
                                     'delta_releases':de['released'],
                                     'gamma_output':ga['after'],'delta_output':de['after']})
                if ga['released'] and de['released'] and ga['unique_successor_dock'] and de['unique_successor_dock']:
                    counts['both_release_distinct_mutable']+=1
            if ga['released'] and de['released']:
                counts['both_release_any_readout']+=1
    return {'counts':dict(counts),'branch_selective_examples':examples}


def helper_design(rng, candidate, helpers):
    """Bounded, pre-contact random local wiring; no rule or post-input changes."""
    u=Universe.from_state(candidate['initial_state'])
    u.capacity=max(u.capacity,220);u.fuel=max(u.fuel,220)
    r,g,p=[candidate['roles'][k] for k in ('receiver','gate','packet')]
    a=u.new_agent('gamma');b=u.new_agent('gamma');n=u.new_agent('gamma')
    u.connect((a,1),(n,0))
    for _ in range(helpers):u.new_agent(rng.choice(('gamma','delta','gamma','delta','epsilon')))
    aux=[(k,j) for k,s in u.agents.items() for j in range(1,ARITY[s]+1)
         if (k,j) not in u.wires and k not in (a,b,n)]
    if len(aux)<2:return None
    taps=((g,1),(p,2)) if rng.random()<.65 and (g,1) in aux and (p,2) in aux else rng.sample(aux,2)
    u.connect((a,0),taps[0]);u.connect((b,0),taps[1])
    for _ in range(rng.randrange(1,5)):
        free=[(k,j) for k,s in u.agents.items() for j in range(ARITY[s]+1)
              if (k,j) not in u.wires and (k,j) not in ((p,0),(g,0))]
        if len(free)<2:break
        for _ in range(10):
            x,y=rng.sample(free,2)
            if x[1]==0 and y[1]==0:continue
            if x!=y:u.connect(x,y);break
    if u.active_pairs():return None
    return u,(r,g,p,a,b,n)


def quick_helper_arm(state,roles,symbol):
    u=Universe.from_state(state)
    r,g,p,a,b,n=roles
    before=token(u,(r,1));u.agents[p]=symbol;u.connect((p,0),(g,0))
    for _ in range(45):
        pairs=u.active_pairs()
        if not pairs:break
        try:u.rewrite(*pairs[0])
        except (RuntimeError,ValueError,AssertionError):return None
    else:return None
    return {'released':n in u.agents and (n,0) not in u.wires,
            'changed':r in u.agents and token(u,(r,1))!=before,
            'after':token(u,(r,1)),
            'receiver_survives':r in u.agents,
            'receiver_mutable':r in u.agents and port_class(u,r,1)=='mutable_auxiliary'}


def helper_survey(seed=30030, attempts=25000):
    rng=random.Random(seed);counts=Counter();samples=retained()
    for _ in range(attempts):
        c=samples[rng.randrange(len(samples))]
        design=helper_design(rng,c,rng.randrange(0,5))
        if design is None:continue
        counts['eligible_designs']+=1
        u,roles=design;state=u.state()
        ga=quick_helper_arm(state,roles,'gamma');de=quick_helper_arm(state,roles,'delta')
        if ga is None or de is None:continue
        counts['valid_both_arms']+=1
        if ga['released'] or de['released']:counts['either_releases']+=1
        if ga['released'] and de['released']:
            counts['both_release']+=1
            if qualifies_readout(ga,de):counts['both_release_distinct_mutable']+=1
    return {'seed':seed,'attempts':attempts,'counts':dict(counts)}


def causal_witness(index=SELECTED_INDEX):
    c=retained()[index];taps=TAP_EXAMPLES[index]
    arms={s:arm(c,taps,s,trace=True) for s in SYMBOLS}
    arms.update({'no_contact':arm(c,taps,'gamma',contact=False,trace=True),
                 'delivery_cut':arm(c,taps,'gamma',cut='delivery',trace=True),
                 'readout_cut':arm(c,taps,'gamma',cut='receiver',trace=True),
                 'latch_a_cut':arm(c,taps,'gamma',cut='latch_a',trace=True),
                 'latch_b_cut':arm(c,taps,'gamma',cut='latch_b',trace=True)})
    assert qualifies_readout(arms['gamma'],arms['delta'])
    assert arms['gamma']['released'] and not arms['delta']['released']
    assert not arms['no_contact']['released'] and not arms['delivery_cut']['released']
    # Readout cut does not suppress release -> not decoded-output-dependent.
    assert arms['readout_cut']['released']
    for x in arms.values():replay_arm(x)
    return arms


def replay_arm(x):
    u=Universe.from_state(x['initial_state'])
    locations={int(n):tuple(p) for n,p in x['initial_locations']}
    roles=x['roles'];r,p=roles['receiver'],roles['payload']
    assert digest(u.state())==x['initial_hash']
    u.agents[p]=x['input']
    assert digest(u.state())==x['prepared_hash']
    if x['contact']:
        locations[roles['carrier']]=DOCK
        u.connect((roles['carrier'],0),(roles['head'],0))
    assert digest(u.state())==x['attached_hash']
    assert positions_state(locations)==x['attached_locations']
    for ev in x['events']:
        previous=set(u.agents)
        assert u.rewrite(*ev['pair'])==ev['rule']
        new=set(u.agents)
        for n in previous-new:locations.pop(n,None)
        for n in new-previous:locations[n]=OUTSIDE
        assert digest(u.state())==ev['world_hash']
        assert digest(positions_state(locations))==ev['locations_hash']
        assert token(u,(r,1))==ev['receiver']
        assert available_dock(u,locations)==ev['dock']
    assert u.state()==x['final_state']
    assert positions_state(locations)==x['final_locations']
    assert digest(u.state())==x['final_hash']
    return len(x['events'])


def robustness(index=SELECTED_INDEX,relabels=32,random_seeds=8):
    c=retained()[index];taps=TAP_EXAMPLES[index]
    ref={s:arm(c,taps,s) for s in SYMBOLS}
    counts=Counter()
    for seed in range(relabels):
        for s in SYMBOLS:
            x=arm(c,taps,s,relabel_seed=seed)
            counts['relabel_checks']+=1
            if (x['after']==ref[s]['after'] and x['released']==ref[s]['released']
                and x['receiver_mutable']==ref[s]['receiver_mutable']):
                counts['relabel_passed']+=1
    for sched in ('min','max','random'):
        for seed in range(random_seeds):
            for s in SYMBOLS:
                x=arm(c,taps,s,scheduler=sched,schedule_seed=seed)
                counts['scheduler_checks']+=1
                if (x['after']==ref[s]['after'] and x['released']==ref[s]['released']
                    and x['receiver_mutable']==ref[s]['receiver_mutable']):
                    counts['scheduler_passed']+=1
    return dict(counts)


def report(*,attempts=25000):
    archive=causal_witness()
    rows={'experiment':'G-030','primary_objective_met':False,
          'coupled_branch_selective_latch_found':True,
          'source_laws_modified':False,
          'tap_survey':tap_survey(),
          'helper_survey':helper_survey(attempts=attempts),
          'robustness':robustness(),
          'archive':archive}
    rows['archived_native_rewrites']=sum(replay_arm(x) for x in archive.values())
    return rows


def main():
    ap=argparse.ArgumentParser();ap.add_argument('action',choices=('run','verify','verify-archive'))
    ap.add_argument('--attempts',type=int,default=25000)
    args=ap.parse_args();path=HERE/'g030_results.json'
    if args.action=='run':
        data=report(attempts=args.attempts)
        path.write_text(json.dumps(data,sort_keys=True,indent=2)+'\n')
    else:
        data=json.loads(path.read_text())
        if args.action=='verify':
            computed=report(attempts=data['helper_survey']['attempts'])
            assert data==computed,'Independent numerical recomputation mismatch'
    count=sum(replay_arm(x) for x in data['archive'].values())
    assert count==data['archived_native_rewrites']
    assert data['primary_objective_met'] is False
    print(json.dumps({'verified':True,'recomputed':args.action!='verify-archive',
        'tap_designs':data['tap_survey']['counts']['designs'],
        'random_designs':data['helper_survey']['attempts'],
        'two_branch_decoding_and_release':data['tap_survey']['counts'].get('both_release_distinct_mutable',0),
        'archived_rewrites':count,'robustness':data['robustness']},sort_keys=True))

if __name__=='__main__':main()
