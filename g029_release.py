"""G-029: protected second-gate release, independent of binary payload type.

Scientific scope: a constant-symbol gamma carrier relays the binary payload to an
unchanged G-027 decoder, while a separate gamma-gamma annihilation exposes one
pre-existing protected second gate at the same idealized spatial dock.  This is
NOT a fully functional, universally decoded two-message channel.
All native transformations are the original Universe.rewrite implementation.
"""
from __future__ import annotations
import argparse, hashlib, itertools, json, random
from collections import Counter
from pathlib import Path

from genesis_kernel import Universe, digest
from g016_port import token
from g019_invariants import port_class
from g028_handoff import retained

HERE=Path(__file__).resolve().parent
SYMBOLS=('gamma','delta')
DOCK=(0,0)
OUTSIDE=(1,0)


def positions_state(locations):
    return [[n,list(p)] for n,p in sorted(locations.items())]


def available_dock(u,locations):
    return sorted(n for n,p in locations.items()
                  if p==DOCK and n in u.agents and (n,0) not in u.wires)


def construct(candidate, *, second_target=None, relabel_seed=None):
    """One initially free dock gate; protected successor and a binary payload.

    The gamma carrier interacts with gamma head.  Their crossed annihilation
    joins the payload principal to the existing decoder principal, and joins
    the cap principals.  The cap pair then annihilates, freeing successor.
    Packet preparation and initial contact remain explicitly external actions.
    """
    u=Universe.from_state(candidate['initial_state'])
    u.capacity=max(u.capacity,220);u.fuel=max(u.fuel,220)
    r,g,p=[candidate['roles'][k] for k in ('receiver','gate','packet')]
    if second_target is not None:
        if second_target in (r,g,p) or second_target not in u.agents or (second_target,0) in u.wires:
            raise ValueError('Second target must be another initially free principal')
    head=u.new_agent('gamma');carrier=u.new_agent('gamma')
    cap_a=u.new_agent('gamma');cap_b=u.new_agent('gamma');next_gate=u.new_agent('gamma')
    u.connect((p,0),(carrier,1))
    u.connect((g,0),(head,2))
    u.connect((carrier,2),(cap_b,0))
    u.connect((head,1),(cap_a,0))
    u.connect((cap_a,1),(next_gate,0))
    if second_target is not None:u.connect((next_gate,2),(second_target,0))
    locations={n:OUTSIDE for n in u.agents}
    locations[head]=DOCK;locations[next_gate]=DOCK
    roles={'receiver':r,'decoder_gate':g,'payload':p,'head':head,
           'carrier':carrier,'cap_a':cap_a,'cap_b':cap_b,
           'next_gate':next_gate,'second_target':second_target}
    if relabel_seed is not None:
        names=sorted(u.agents);new=names[:];random.Random(relabel_seed).shuffle(new)
        mapping=dict(zip(names,new))
        v=Universe(capacity=u.capacity,fuel=u.fuel,next_id=u.next_id,tick=u.tick)
        v.agents={mapping[n]:s for n,s in u.agents.items()}
        for a,b in u.wires.items():
            if a<b:v.connect((mapping[a[0]],a[1]),(mapping[b[0]],b[1]))
        u=v;locations={mapping[n]:pos for n,pos in locations.items()}
        roles={k:(mapping[val] if val is not None else None) for k,val in roles.items()}
    u.validate()
    assert not u.active_pairs()
    assert available_dock(u,locations)==[roles['head']]
    assert (roles['next_gate'],0) in u.wires
    return u,locations,roles


def update_positions(locations,u,old_ids,pair):
    new_ids=set(u.agents)
    # No new nodes are produced at the initial dock: carrier and head annihilate.
    for n in old_ids-new_ids:locations.pop(n,None)
    for n in new_ids-old_ids:locations[n]=OUTSIDE


def drain(u,locations,r,*,scheduler='min',schedule_seed=0,trace=False,events=None,phase='first'):
    rng=random.Random(schedule_seed);rules=[]
    for i in range(100):
        pairs=u.active_pairs()
        if not pairs:return rules
        pair=pairs[0] if scheduler=='min' else pairs[-1] if scheduler=='max' else rng.choice(pairs)
        before=set(u.agents)
        rule=u.rewrite(*pair);rules.append(rule)
        update_positions(locations,u,before,pair)
        if trace:events.append({'type':'native_rewrite','phase':phase,'pair':list(pair),'rule':rule,
                                'world_hash':digest(u.state()),
                                'locations_hash':digest(positions_state(locations)),
                                'receiver':token(u,(r,1)),
                                'dock':available_dock(u,locations)})
    raise RuntimeError('Native horizon exceeded')


def first(candidate,symbol,*,second_target=None,contact=True,cut=None,
          scheduler='min',schedule_seed=0,relabel_seed=None,trace=False):
    if symbol not in SYMBOLS:raise ValueError('Unknown input')
    u,locations,roles=construct(candidate,second_target=second_target,relabel_seed=relabel_seed)
    r=roles['receiver'];p=roles['payload'];head=roles['head'];carrier=roles['carrier'];nxt=roles['next_gate']
    if cut is not None:
        cutport={'release':(head,1),'decode':(carrier,1)}.get(cut)
        if cutport is None:raise ValueError('Unknown cut')
        other=u.wires.pop(cutport);u.wires.pop(other)
    initial=u.state();initial_locations=positions_state(locations)
    before=token(u,(r,1))
    u.agents[p]=symbol
    prepared=u.state()
    events=[]
    if contact:
        assert available_dock(u,locations)==[head]
        locations[carrier]=DOCK
        u.connect((carrier,0),(head,0))
    attached=u.state();attached_locations=positions_state(locations)
    assert token(u,(r,1))==before
    assert (nxt,0) in u.wires, 'Host cannot release next gate'
    rules=drain(u,locations,r,scheduler=scheduler,schedule_seed=schedule_seed,trace=trace,events=events) if contact else []
    after=token(u,(r,1))
    out={'input':symbol,'contact':contact,'cut':cut,'second_target':second_target,
         'before':before,'after':after,'changed':before!=after,
         'receiver_survives':r in u.agents,
         'receiver_mutable':r in u.agents and port_class(u,r,1)=='mutable_auxiliary',
         'released':nxt in u.agents and (nxt,0) not in u.wires,
         'same_successor_survives':nxt in u.agents,
         'caps_consumed':roles['cap_a'] not in u.agents and roles['cap_b'] not in u.agents,
         'unique_dock':available_dock(u,locations)==[nxt],
         'rules':rules,'native_rewrites':len(rules),
         'initial_hash':digest(initial),'prepared_hash':digest(prepared),
         'attached_hash':digest(attached),'final_hash':digest(u.state()),
         'roles':roles,'quiescent':not u.active_pairs()}
    if trace:
        out.update({'initial_state':initial,'initial_locations':initial_locations,
                    'prepared_state':prepared,'attached_state':attached,
                    'attached_locations':attached_locations,'final_state':u.state(),
                    'final_locations':positions_state(locations),'events':events})
    return out


def two_messages(candidate,first_symbol,second_symbol,second_target,*,trace=False,scheduler='min',seed=0):
    # First-state reconstruction uses exactly the first() preparation/contact rules.
    # The actual second packet is added only AFTER the first decoder has quiesced.
    a=first(candidate,first_symbol,second_target=second_target,trace=True,
            scheduler=scheduler,schedule_seed=seed)
    u=Universe.from_state(a['final_state'])
    locations={int(n):tuple(pos) for n,pos in a['final_locations']}
    roles=a['roles'];r=roles['receiver'];nxt=roles['next_gate']
    assert available_dock(u,locations)==[nxt]
    prior=token(u,(r,1))
    presecond=u.state();events=[]
    second_carrier=u.new_agent('gamma')
    second_payload=u.new_agent(second_symbol)
    u.connect((second_payload,1),(second_payload,2))
    u.connect((second_payload,0),(second_carrier,1))
    locations[second_carrier]=OUTSIDE;locations[second_payload]=OUTSIDE
    prepared=u.state()
    assert token(u,(r,1))==prior
    assert available_dock(u,locations)==[nxt]
    locations[second_carrier]=DOCK
    u.connect((second_carrier,0),(nxt,0))
    attached=u.state();attached_locations=positions_state(locations)
    assert token(u,(r,1))==prior
    rules=drain(u,locations,r,trace=trace,events=events,phase='second',
                scheduler=scheduler,schedule_seed=seed+100)
    after=token(u,(r,1))
    out={'word':first_symbol[0]+second_symbol[0],
         'first_output':prior,'second_output':after,
         'second_changed':prior!=after,'receiver_survives':r in u.agents,
         'receiver_mutable':r in u.agents and port_class(u,r,1)=='mutable_auxiliary',
         'second_native_rewrites':len(rules),'second_rules':rules,
         'first':a if trace else {k:a[k] for k in ('after','released','receiver_mutable','native_rewrites')},
         'first_second_dock':nxt,'second_prepared_hash':digest(prepared),
         'second_attached_hash':digest(attached),'final_hash':digest(u.state())}
    if trace:out.update({'second_initial_state':presecond,'second_prepared_state':prepared,
                         'second_attached_state':attached,'second_attached_locations':attached_locations,
                         'second_final_state':u.state(),'second_final_locations':positions_state(locations),
                         'second_carrier_id':second_carrier,'second_payload_id':second_payload,
                         'second_events':events})
    return out


def followup_targets(candidate):
    u=Universe.from_state(candidate['initial_state'])
    reserved=set(candidate['roles'].values())
    return [n for n in sorted(u.agents) if n not in reserved and (n,0) not in u.wires]


def survey():
    samples=retained();first_results=[];targets=[]
    for i,c in enumerate(samples):
        arms={s:first(c,s) for s in SYMBOLS}
        first_results.append({'witness':i,'distinct':arms['gamma']['after']!=arms['delta']['after'],
          'both_released':all(v['released'] and v['caps_consumed'] and v['unique_dock'] and v['receiver_mutable'] and v['changed'] for v in arms.values()),
          'gamma_native_rewrites':arms['gamma']['native_rewrites'],
          'delta_native_rewrites':arms['delta']['native_rewrites']})
        for gate in followup_targets(c):
            outcomes={a[0]+b[0]:two_messages(c,a,b,gate) for a,b in itertools.product(SYMBOLS,repeat=2)}
            bothchange=all(v['second_changed'] for v in outcomes.values())
            bothmutable=all(v['receiver_mutable'] for v in outcomes.values())
            distinguish=all(outcomes[a[0]+'g']['second_output']!=outcomes[a[0]+'d']['second_output'] for a in SYMBOLS)
            targets.append({'witness':i,'target':gate,'all_second_changed':bothchange,
              'all_second_mutable':bothmutable,'second_decoded':distinguish,
              'full_handoff':bothchange and bothmutable and distinguish,
              'four_words':{k:{'changed':v['second_changed'],'mutable':v['receiver_mutable'],
                               'output':v['second_output']} for k,v in outcomes.items()}})
    return {'experiment':'G-029','witnesses':len(samples),'first_results':first_results,
      'first_branch_independent_releases':sum(x['distinct'] and x['both_released'] for x in first_results),
      'second_target_count':len(targets),
      'target_second_change_distribution':{str(k):v for k,v in sorted(Counter(sum(int(v['changed']) for v in x['four_words'].values()) for x in targets).items())},
      'full_two_message_handoffs':sum(x['full_handoff'] for x in targets),
      'second_targets':targets,'fixed_dock_evaluated':True,
      'limitation':'Second payload uses a fixed extra initially free decoder principal connected through released gate; none decodes all four words with mutable output.'}


def replay_first(x):
    u=Universe.from_state(x['initial_state']);roles=x['roles']
    pos={n:tuple(place) for n,place in x['initial_locations']}
    assert digest(u.state())==x['initial_hash']
    cut=x['cut']
    if cut:
        # Cut is already part of initial_state.  No changes needed.
        pass
    u.agents[roles['payload']]=x['input']
    assert digest(u.state())==x['prepared_hash']
    if x['contact']:
        assert available_dock(u,pos)==[roles['head']]
        pos[roles['carrier']]=DOCK
        u.connect((roles['carrier'],0),(roles['head'],0))
    assert digest(u.state())==x['attached_hash']
    assert digest(positions_state(pos))==digest(x['attached_locations'])
    for ev in x['events']:
        old=set(u.agents)
        assert u.rewrite(*ev['pair'])==ev['rule']
        update_positions(pos,u,old,ev['pair'])
        assert digest(u.state())==ev['world_hash']
        assert digest(positions_state(pos))==ev['locations_hash']
        assert token(u,(roles['receiver'],1))==ev['receiver']
        assert available_dock(u,pos)==ev['dock']
    assert digest(u.state())==x['final_hash']
    assert u.state()==x['final_state']
    assert positions_state(pos)==x['final_locations']
    return len(x['events'])


def replay_two(x):
    count=replay_first(x['first'])
    u=Universe.from_state(x['second_initial_state'])
    roles=x['first']['roles'];locations={n:tuple(p) for n,p in x['first']['final_locations']}
    assert u.state()==x['first']['final_state']
    carrier=u.new_agent('gamma');payload=u.new_agent('gamma' if x['word'][1]=='g' else 'delta')
    assert (carrier,payload)==(x['second_carrier_id'],x['second_payload_id'])
    u.connect((payload,1),(payload,2));u.connect((payload,0),(carrier,1))
    locations[carrier]=OUTSIDE;locations[payload]=OUTSIDE
    assert u.state()==x['second_prepared_state']
    assert available_dock(u,locations)==[roles['next_gate']]
    locations[carrier]=DOCK
    u.connect((carrier,0),(roles['next_gate'],0))
    assert u.state()==x['second_attached_state']
    assert positions_state(locations)==x['second_attached_locations']
    for ev in x['second_events']:
        prior=set(u.agents)
        assert u.rewrite(*ev['pair'])==ev['rule']
        update_positions(locations,u,prior,ev['pair'])
        assert digest(u.state())==ev['world_hash']
        assert digest(positions_state(locations))==ev['locations_hash']
        assert token(u,(roles['receiver'],1))==ev['receiver']
        assert available_dock(u,locations)==ev['dock']
    assert u.state()==x['second_final_state']
    assert positions_state(locations)==x['second_final_locations']
    assert digest(u.state())==x['final_hash']
    return count+len(x['second_events'])


def make_archive():
    candidate=retained()[1]
    controls={
      'gamma':first(candidate,'gamma',trace=True),
      'delta':first(candidate,'delta',trace=True),
      'no_contact':first(candidate,'gamma',contact=False,trace=True),
      'release_cut':first(candidate,'gamma',cut='release',trace=True),
      'decode_cut':first(candidate,'gamma',cut='decode',trace=True),
    }
    target=10
    second={a[0]+b[0]:two_messages(candidate,a,b,target,trace=True)
            for a,b in itertools.product(SYMBOLS,repeat=2)}
    return {'first_controls':controls,'second_target':target,'second_words':second,
            'note':'Fixed dock gate is released after either first input; second input does not meet four-word decoder criterion.'}


def replay_archive(archive):
    n=0
    for x in archive['first_controls'].values():n+=replay_first(x)
    for x in archive['second_words'].values():n+=replay_two(x)
    return n


def robustness(relabel_trials=32,random_trials=12):
    result={'relabels':0,'relabel_total':0,'schedulers':0,'scheduler_total':0}
    for c in retained():
        reference={s:first(c,s) for s in SYMBOLS}
        outputs={s:reference[s]['after'] for s in SYMBOLS}
        for i in range(relabel_trials):
            result['relabel_total']+=1
            rows={s:first(c,s,relabel_seed=10000+i) for s in SYMBOLS}
            result['relabels']+=int(all(rows[s]['after']==outputs[s] and rows[s]['released'] and
                        rows[s]['unique_dock'] and rows[s]['receiver_mutable'] for s in SYMBOLS))
        for scheduler in ('min','max','random'):
            for seed in range(random_trials):
                result['scheduler_total']+=1
                rows={s:first(c,s,scheduler=scheduler,schedule_seed=seed) for s in SYMBOLS}
                result['schedulers']+=int(all(rows[s]['after']==outputs[s] and rows[s]['released'] and
                         rows[s]['unique_dock'] and rows[s]['receiver_mutable'] for s in SYMBOLS))
    return result


def run_report():
    report={'experiment':'G-029','survey':survey(),'robustness':robustness(),
            'archive':make_archive(),'founding_laws_changed':False,
            'full_objective_met':False}
    report['archived_rewrites_verified']=replay_archive(report['archive'])
    return report


def main():
    parser=argparse.ArgumentParser();parser.add_argument('command',choices=('run','verify','verify-archive'))
    args=parser.parse_args()
    path=HERE/'g029_results.json'
    if args.command=='run':
        report=run_report()
        path.write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
    else:
        report=json.loads(path.read_text())
        if args.command=='verify':
            actual=run_report()
            assert report==actual,'G-029 recomputation mismatch'
    count=replay_archive(report['archive'])
    assert report['survey']['first_branch_independent_releases']==6
    assert report['survey']['full_two_message_handoffs']==0
    assert count==report['archived_rewrites_verified']
    print(json.dumps({'verified':True,'recompute':args.command!='verify-archive',
                      'first_successes':report['survey']['first_branch_independent_releases'],
                      'second_targets':report['survey']['second_target_count'],
                      'two_message_handoffs':report['survey']['full_two_message_handoffs'],
                      'archived_rewrites':count,'robustness':report['robustness']},sort_keys=True))

if __name__=='__main__':main()
