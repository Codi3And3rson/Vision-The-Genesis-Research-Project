"""G-039: native-armed third contact and three-bit TERMINAL discrimination.

Constructed bridge is host-built BEFORE inputs, while all computation is the
unmodified founding Universe.rewrite. First payload assignment and all three
physical input contacts, including packet manufacture, remain host actions.
Native release of the third port occurs during FIRST message, not the second.
Eight terminal readouts are NOT a renewable communication channel.
"""
from __future__ import annotations

import argparse
import hashlib
import itertools
import json
from collections import Counter
from pathlib import Path

from genesis_kernel import Universe, digest
from g016_port import token
from g019_invariants import port_class
from g025_codec import pairings
from g036_selector import available, drain, relabel
from g037_coupling import SYMS, build as inherited_build, contact_second

ROOT = Path(__file__).resolve().parent
KERNEL_SHA = '67ae1afcbac32ca8d6422c95c331dfda5bba367cda8d6d4cfd2b85b9cec1ace2'
BRIDGE_BINDING = (12, 1)
THIRD_PACKET_HELPER = 'gamma'
THIRD_PACKET_SHAPE = ((1, 2),)  # input aux2 -> helper principal0


def observe(u: Universe, r: dict) -> dict:
    receiver = r['receiver']
    return {'port1': token(u, (receiver, 1)), 'port2': token(u, (receiver, 2))}


def built_world(*, relabel_seed=None, third_binding=BRIDGE_BINDING, decoy=False):
    """All graph construction done before first input. No precontact active pair."""
    u, r = inherited_build()
    r = dict(r, third=u.new_agent('gamma'), anchor=4)
    u.connect((r['third'], 0), third_binding)
    u.connect((r['third'], 1), (r['anchor'], 0))
    if decoy:
        r['decoy'] = u.new_agent('delta')  # isolated, independent gate
    u.validate()
    assert not u.active_pairs() and not available(u, r)
    assert (r['third'], 0) in u.wires
    if relabel_seed is not None:
        u, r = relabel(u, r, relabel_seed)
    return u, r


def contacts_and_rewrites(a, b, *, scheduler='min', seed=0,
                          relabel_seed=None, third_binding=BRIDGE_BINDING,
                          decoy=False, trace=False):
    """Return both staged words with before/after host boundaries explicit."""
    if a not in SYMS or b not in SYMS:
        raise ValueError('Inputs must be gamma or delta')
    u, r = built_world(relabel_seed=relabel_seed, third_binding=third_binding, decoy=decoy)
    initial = u.state()
    initial_receiver = observe(u, r)
    u.agents[r['payload']] = a  # host input symbol assignment
    u.validate()
    first_prepared = u.state()
    u.connect((r['input_carrier'], 0), (r['head'], 0))  # host contact
    first_contacted = u.state()
    assert observe(u, r) == initial_receiver
    ev1 = drain(u, scheduler=scheduler, seed=seed, trace=trace, horizon=110)
    first_final = u.state()
    if r['receiver'] not in u.agents or u.active_pairs() or len(available(u, r)) != 1:
        raise AssertionError('First-stage decoder invariants failed')
    first_observation = observe(u, r)
    first_third_free = (r['third'], 0) not in u.wires
    second_previous = observe(u, r)
    second_meta = contact_second(u, r, b)
    second_contacted = u.state()
    assert observe(u, r) == second_previous  # no host-written readout
    ev2 = drain(u, scheduler=scheduler, seed=seed+100001, trace=trace, horizon=130)
    second_final = u.state()
    if r['receiver'] not in u.agents or u.active_pairs():
        raise AssertionError('Second-stage terminal invariants failed')
    second_observation = observe(u, r)
    second_third_free = (r['third'], 0) not in u.wires
    data = {'word': a+b, 'roles': r,
            'first': {'observation': first_observation, 'tick_delta': first_final['tick']-first_contacted['tick'],
                      'third_gate_free': first_third_free, 'selected_slot': second_meta['slot']},
            'second': {'observation': second_observation,
                       'tick_delta': second_final['tick']-second_contacted['tick'],
                       'third_gate_free': second_third_free,
                       'port2_class': port_class(u, r['receiver'], 2),
                       'native_second_changed_port2': second_previous['port2'] != second_observation['port2']},
            'construction': {'first_payload_assignment_host': True,
                             'first_contact_host': True,
                             'second_packet_manufacture_and_contact_host': True,
                             'original_circuit_and_bridge_host_built': True}}
    if trace:
        data['states'] = {'initial': initial, 'first_prepared': first_prepared,
                          'first_contacted': first_contacted, 'first_final': first_final,
                          'second_contacted': second_contacted, 'second_final': second_final}
        data['native_events'] = {'first': ev1, 'second': ev2}
    return u, r, data


def third_contact(u, r, symbol, *, scheduler='min', seed=0, mode='witness', trace=False):
    """Create fixed-geometry two-agent packet; contact selected predeclared port.

    'sham': manufacture but no contact, 'decoy': contact a prebuilt isolated
    gate instead of third. Both are EXPLICIT counterfactual host choices.
    """
    if symbol not in SYMS or mode not in ('witness', 'sham', 'decoy'):
        raise ValueError((symbol, mode))
    before = observe(u, r)
    before_state = u.state()
    msg = u.new_agent(symbol)
    helper = u.new_agent(THIRD_PACKET_HELPER)
    u.connect((msg, 2), (helper, 0))
    if u.active_pairs():
        raise AssertionError('Packet internally active before host contact')
    if mode != 'sham':
        contact = r['third'] if mode == 'witness' else r['decoy']
        if (contact, 0) in u.wires:
            raise AssertionError('Third interface was not released')
        u.connect((msg, 0), (contact, 0))
    contacted = u.state()
    if observe(u, r) != before:
        raise AssertionError('External contact directly altered the receiver')
    events = drain(u, scheduler=scheduler, seed=seed+200003, trace=trace, horizon=160)
    after = observe(u, r)
    if r['receiver'] not in u.agents or u.active_pairs():
        raise AssertionError('Third-stage receiver lost or not quiescent')
    result = {'symbol': symbol, 'mode': mode, 'before': before, 'after': after,
              'port1_changed_by_native': before['port1'] != after['port1'],
              'port2_unchanged': before['port2'] == after['port2'],
              'port1_class': port_class(u, r['receiver'], 1),
              'port2_class': port_class(u, r['receiver'], 2),
              'native_rewrites': u.tick-contacted['tick'],
              'receiver_survives': True, 'quiescent': True,
              'host_packet_manufacture': True, 'host_packet_contact': mode != 'sham',
              'host_prebuilt_decoy': mode == 'decoy',
              'final_hash': digest(u.state())}
    if trace:
        result['states'] = {'before_manufacture': before_state,
                            'contacted': contacted, 'final': u.state()}
        result['native_events'] = events
    return result


def experiment(a, b, c, *, mode='witness', scheduler='min', seed=0,
               relabel_seed=None, trace=False):
    u, r, history = contacts_and_rewrites(a, b, scheduler=scheduler, seed=seed,
                                          relabel_seed=relabel_seed,
                                          decoy=mode == 'decoy', trace=trace)
    if mode == 'witness' and not history['second']['third_gate_free']:
        raise AssertionError('Predeclared third gate missing')
    third = third_contact(u, r, c, scheduler=scheduler, seed=seed, mode=mode, trace=trace)
    return {'word':a+b+c, 'history':history, 'third': third}


def truth(*, scheduler='min', seed=0, relabel_seed=None, trace=False):
    rows = {''.join(word): experiment(*word, scheduler=scheduler, seed=seed,
                                     relabel_seed=relabel_seed, trace=trace)
            for word in itertools.product(SYMS, repeat=3)}
    second = {w[:-len('gamma')]: entry['history']['second']['observation'] for w, entry in rows.items() if w.endswith('gamma')}
    signatures = {w: json.dumps(e['third']['after'], sort_keys=True) for w,e in rows.items()}
    return {'rows': rows, 'eight_distinct_terminal_codes': len(set(signatures.values()))==8,
            'four_second_distinct': len({json.dumps(o['port2'],sort_keys=True) for o in second.values()})==4,
            'all_first_stage_release': all(x['history']['first']['third_gate_free'] for x in rows.values()),
            'all_second_stage_third_gate_available': all(x['history']['second']['third_gate_free'] for x in rows.values()),
            'all_second_native_port2_changes': all(x['history']['second']['native_second_changed_port2'] for x in rows.values()),
            'all_third_native_port1_changes': all(x['third']['port1_changed_by_native'] and
                                                 x['third']['native_rewrites']>0 for x in rows.values()),
            'all_third_port2_unchanged': all(x['third']['port2_unchanged'] for x in rows.values()),
            'all_survive_quiescent': all(x['third']['receiver_survives'] and x['third']['quiescent'] for x in rows.values()),
            'mutable_first_port_after_third': sum(x['third']['port1_class']=='mutable_auxiliary' for x in rows.values()),
            'principal_locks_second_port': sum(x['third']['port2_class']=='absorbing_principal' for x in rows.values())}


def release_sweep():
    """Complete finite one-bridge family: 7 free aux anchors x 2 symbols x
    2 output ports x (unlinked or 6 alternate free aux endpoints) = 196.
    This tests third-gate release, not three-message acceptance.
    """
    base, _ = inherited_build()
    open_aux = [(n,i) for n,s in base.agents.items() if s in SYMS
                for i in (1,2) if (n,i) not in base.wires]
    counts=Counter();examples=[]
    for anchor,typ,out in itertools.product(open_aux,SYMS,(1,2)):
        for other in [None]+[q for q in open_aux if q!=anchor]:
            counts['attempted'] += 1
            z,r=inherited_build()
            t=z.new_agent(typ)
            z.connect((t,0),anchor)
            z.connect((t,out),(4,0))
            if other is not None:
                z.connect((t,3-out),other)
            if z.active_pairs():
                counts['prematurely_active']+=1
                continue
            firststates={};valid=True
            for a in SYMS:
                u=Universe.from_state(z.state())
                try:
                    u.agents[r['payload']]=a
                    u.connect((r['input_carrier'],0),(r['head'],0))
                    drain(u,horizon=110)
                    if u.active_pairs() or len(available(u,r))!=1 or t not in u.agents:
                        raise ValueError('Invalid first stage')
                except (ValueError,AssertionError,RuntimeError):
                    valid=False;break
                firststates[a]=u.state()
            if not valid:continue
            counts['valid_first']+=1
            secondstates={}
            for a,b in itertools.product(SYMS,repeat=2):
                u=Universe.from_state(firststates[a])
                try:
                    contact_second(u,r,b)
                    drain(u,horizon=130)
                    if u.active_pairs() or t not in u.agents or r['receiver'] not in u.agents:
                        raise ValueError('Invalid second stage')
                except (ValueError,AssertionError,RuntimeError):
                    valid=False;break
                secondstates[a+b]=u.state()
            if not valid:continue
            counts['valid_second']+=1
            if not all((t,0) not in Universe.from_state(s).wires for s in secondstates.values()):
                continue
            counts['released_all_four_after_second']+=1
            released_first=all((t,0) not in Universe.from_state(s).wires for s in firststates.values())
            if released_first:counts['also_released_both_after_first']+=1
            tok=[json.dumps(token(Universe.from_state(s),(r['receiver'],2)),sort_keys=True)
                 for s in secondstates.values()]
            if len(set(tok))==4:
                counts['released_and_four_distinct']+=1
                if len(examples)<4:
                    examples.append({'anchor':list(anchor),'bridge_symbol':typ,
                                     'bridge_output':out,
                                     'extra_endpoint':list(other) if other else None,
                                     'already_released_both_after_first':released_first})
    return {'scope':'One added gamma/delta bridge, principal to one of seven initially free auxiliaries, one aux to anchor principal, optional spare aux to another free auxiliary; no other edits.',
            'counts':dict(counts),'witnesses':examples}


def packet_sweep():
    """Enumerate 2- and 3-agent third packets on the chosen prelock bridge.

    Helpers are gamma/delta; each packet geometry is input-symbol-independent.
    The exact same third principal is contacted for all eight words.
    """
    states={}; r=None
    for a,b in itertools.product(SYMS,repeat=2):
        u,r,history=contacts_and_rewrites(a,b)
        states[a+b]=u.state()
    pre={w:observe(Universe.from_state(s),r) for w,s in states.items()}
    panels=[]
    for n in (2,3):
        counts=Counter();examples=[]
        ports_n=2+3*(n-1)
        for helpers in itertools.product(SYMS, repeat=n-1):
            for shape in pairings(ports_n):
                if n==3 and (2,5) in shape:
                    counts['precontact_active_skipped']+=1
                    continue
                counts['attempted']+=1
                outputs={};valid=True
                for word in states:
                    for bit in SYMS:
                        u=Universe.from_state(states[word])
                        packet=[u.new_agent(x) for x in (bit,)+helpers]
                        ports=[(packet[0],1),(packet[0],2)] + [(q,j) for q in packet[1:] for j in range(3)]
                        try:
                            for i,j in shape:u.connect(ports[i],ports[j])
                            if u.active_pairs():raise ValueError('Packet active before contact')
                            u.connect((packet[0],0),(r['third'],0))
                            if observe(u,r)!=pre[word]:raise AssertionError('Host changed receiver')
                            drain(u,horizon=130)
                            if u.active_pairs() or r['receiver'] not in u.agents:raise ValueError('Nonterminal')
                        except (ValueError,RuntimeError,AssertionError):
                            valid=False;break
                        obs=observe(u,r)
                        outputs[word+bit]={'observation':obs, 'mutable':port_class(u,r['receiver'],1)=='mutable_auxiliary'}
                    if not valid:break
                if not valid:continue
                counts['valid_eight']+=1
                distinct=len({json.dumps(x['observation'],sort_keys=True) for x in outputs.values()})==8
                changed=all(
                               outputs[w+c]['observation']['port1']!=pre[w]['port1'] and
                               outputs[w+c]['observation']['port2']==pre[w]['port2']
                               for w in states for c in SYMS)
                mutable=sum(x['mutable'] for x in outputs.values())
                counts['max_mutable_any_valid']=max(counts['max_mutable_any_valid'],mutable)
                if distinct:counts['eight_unique']+=1
                if distinct and changed:
                    counts['eight_unique_all_causal']+=1
                    counts['max_mutable_all_causal']=max(counts['max_mutable_all_causal'],mutable)
                    if len(examples)<3:
                        examples.append({'helpers':list(helpers),'shape':[list(p) for p in shape],
                                         'mutable_port1_after_third':mutable})
        panels.append({'third_packet_agents':n,'counts':dict(counts),'causal_examples':examples})
    return {'scope':'All labeled partial matchings on message auxiliary and fixed gamma/delta helpers (2-agent and 3-agent packet families); host contact to released bridge principal; native drain only.',
            'panels':panels}


def controls():
    results={}
    for mode in ('sham','decoy'):
        rows={''.join(w):experiment(*w,mode=mode)['third']
              for w in itertools.product(SYMS,repeat=3)}
        results[mode]={'tested':len(rows),'receiver_unchanged':sum(x['before']==x['after'] for x in rows.values()),
                       'native_rewrites':sum(x['native_rewrites'] for x in rows.values()),
                       'contact_was_host':mode=='decoy'}
    # Construct protected alternative BEFORE first input; no rescue/rewrite after construction.
    remained=[]
    for a,b in itertools.product(SYMS,repeat=2):
        u,r,h=contacts_and_rewrites(a,b,third_binding=(9,1))
        remained.append((r['third'],0) in u.wires and not h['second']['third_gate_free'])
    results['static_blocker']={'tested':4,'third_gate_stays_protected':all(remained)}
    return results


def robustness(relabels=32, random_schedules=24):
    cases=[('min',0,None),('max',0,None)]
    cases += [('random',i,None) for i in range(random_schedules)]
    cases += [('min',0,i) for i in range(relabels)]
    counts=Counter();issues=[]
    for scheduler,seed,label in cases:
        counts['paired_conditions']+=1
        t=None
        try:
            t=truth(scheduler=scheduler,seed=seed,relabel_seed=label)
            valid=all(t[k] for k in ('eight_distinct_terminal_codes', 'four_second_distinct',
                    'all_first_stage_release','all_second_stage_third_gate_available',
                    'all_second_native_port2_changes','all_third_native_port1_changes',
                    'all_third_port2_unchanged','all_survive_quiescent'))
        except (AssertionError,RuntimeError,ValueError) as exc:
            valid=False
            if len(issues)<8:issues.append({'scheduler':scheduler,'seed':seed,'relabel':label,'error':str(exc)})
        if valid:counts['passed']+=1
        elif len(issues)<8:issues.append({'scheduler':scheduler,'seed':seed,'relabel':label,'failed_checks':{k:v for k,v in t.items() if k!='rows'} if t else None})
    return {'counts':dict(counts),'issues':issues}


def replay_stage(contacted,events,expected):
    """Replay only native Universe.rewrite steps; host snapshots are explicit."""
    u=Universe.from_state(contacted)
    for event in events:
        assert u.rewrite(*event['pair'])==event['rule']
        assert digest(u.state())==event['hash']
    assert u.state()==expected
    return True


def release_report(*,full=True):
    base=truth(trace=True)
    report={'experiment':'G-039', 'kernel_sha256':hashlib.sha256((ROOT/'genesis_kernel.py').read_bytes()).hexdigest(),
            'hypothesis':'A host-prebuilt prelock bridge can be natively released and later serve as a fixed third contact, without repairing old principal locks.',
            'witness':base,
            'host_provenance':{'initial_circuit':True,'bridge':True,'first_input_assignment':True,
                               'first_contact':True,'second_packet_build_and_contact':True,
                               'third_packet_build_and_contact':True,
                               'native_transition_engine':'unchanged Universe.rewrite'},
            'controls':controls(),
            'limits':{'third_gate_released_after_first_not_second':True,
                      'two_locked_second_port_outcomes_remain_after_third':True,
                      'all_terminal_not_renewable':True,
                      'no_autonomous_input_manufacture':True,
                      'no_independent_life_or_intelligence_claim':True}}
    if full:
        report['prelock_bridge_sweep']=release_sweep()
        report['third_packet_sweep']=packet_sweep()
        report['schedule_and_relabel_robustness']=robustness()
    return report


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--out',default=str(ROOT/'g039_results.json'))
    p.add_argument('--quick',action='store_true',help='Omit bounded sweeps and robustness')
    args=p.parse_args()
    result=release_report(full=not args.quick)
    Path(args.out).write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
    print(json.dumps({'experiment':'G-039', 'eight_unique':result['witness']['eight_distinct_terminal_codes'],
                      'all_third_causal':result['witness']['all_third_native_port1_changes'],
                      'gate_released_after_first':result['witness']['all_first_stage_release'],
                      'release_sweep':result.get('prelock_bridge_sweep',{}).get('counts'),
                      'packet_sweep':result.get('third_packet_sweep',{}).get('panels')},indent=2))
