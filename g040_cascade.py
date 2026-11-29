"""G-040: fixed-port, second-triggered third gate; finite prebuilt bit cascade.

Only genesis_kernel.Universe.rewrite computes. All geometry is manufactured
before input one, except external packet manufacture and host physical contact.
No word-dependent host selection of an internal target. Each stage contacts the
same *predeclared physical gate ID* across all word histories at that stage.
This is an explicitly finite host-driven protocol, NOT auto-regeneration.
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
from g036_selector import drain, relabel
from g039_diversion import built_world
from g025_codec import pairings

ROOT = Path(__file__).resolve().parent
SYMS = ('gamma', 'delta')
# Message auxiliary-1 to DELTA helper principal, auxiliary-2 to GAMMA helper
# principal. Both helper auxiliaries are free before contact.
PACKET_HELPERS = ('gamma', 'delta')
PACKET_SHAPE = ((0, 5), (1, 2))
KERNEL_SHA = '67ae1afcbac32ca8d6422c95c331dfda5bba367cda8d6d4cfd2b85b9cec1ace2'


def build(depth=4, *, relabel_seed=None, decoy=False):
    """All gates, clocks, receivers and delivery routes prebuilt and dormant.

    First output: original receiver aux 2.
    Second output: original receiver aux 1, after one fixed-gate contact.
    Later outputs: new *distinct* delta receiver aux 1 per input bit.
    A stage's gamma gate auxiliary 2 connects to a delta 'clock', whose
    auxiliary 2 protects the next gamma gate's principal. The new gate
    becomes free when the clock is consumed in the stage's native rewrites.
    """
    if not isinstance(depth, int) or not 3 <= depth <= 9:
        raise ValueError('Tested geometry supports stage depths from 3 to 9')
    u, roles = built_world()
    roles['gate_2'] = roles['third']
    for stage in range(3, depth + 1):
        old_gate = roles[f'gate_{stage-1}']
        clock = u.new_agent('delta')
        gate = u.new_agent('gamma')
        anchor = u.new_agent('delta')
        receiver = u.new_agent('delta')
        stopper = u.new_agent('gamma')
        roles.update({f'clock_{stage}': clock, f'gate_{stage}': gate,
                      f'anchor_{stage}': anchor, f'lane_{stage}': receiver,
                      f'stopper_{stage}': stopper})
        u.connect((old_gate, 2), (clock, 0))
        u.connect((clock, 2), (gate, 0))
        u.connect((gate, 1), (anchor, 0))
        u.connect((anchor, 1), (receiver, 1))
        u.connect((anchor, 2), (stopper, 0))
    if decoy:
        roles['decoy'] = u.new_agent('delta')
    u.validate()
    assert not u.active_pairs()
    assert all((roles[f'gate_{i}'], 0) in u.wires for i in range(2, depth+1))
    if relabel_seed is not None:
        u, roles = relabel(u, roles, relabel_seed)
    return u, roles


def output_ports(roles, depth):
    return [(roles['receiver'],2), (roles['receiver'],1)] + [
        (roles[f'lane_{stage}'],1) for stage in range(3,depth+1)]


def observations(u, roles, depth):
    ports = output_ports(roles, depth)
    return [token(u, q) for q in ports]


def statuses(u, roles, depth):
    return {str(i): ('consumed' if roles[f'gate_{i}'] not in u.agents
                      else 'free' if (roles[f'gate_{i}'],0) not in u.wires
                      else 'protected') for i in range(2,depth+1)}


def external_packet(u, gate_id, symbol):
    """Host manufactures exact same packet and contacts fixed physical port."""
    if symbol not in SYMS:
        raise ValueError(symbol)
    msg, hgamma, hdelta = [u.new_agent(x) for x in (symbol,)+PACKET_HELPERS]
    ports = [(msg,1),(msg,2), (hgamma,0),(hgamma,1),(hgamma,2),
             (hdelta,0),(hdelta,1),(hdelta,2)]
    for a,b in PACKET_SHAPE:
        u.connect(ports[a],ports[b])
    assert not u.active_pairs(), 'Packet must be dormant until contact'
    if (gate_id,0) in u.wires:
        raise AssertionError('Host contact cannot override protected gate')
    u.connect((msg,0),(gate_id,0))
    u.validate()
    return [msg,hgamma,hdelta]


def run(word, *, scheduler='min', seed=0, relabel_seed=None, trace=False,
        mode='witness'):
    """Run one fresh world for the complete word and check native causality."""
    word = tuple(word)
    depth = len(word)
    if any(x not in SYMS for x in word):
        raise ValueError('Invalid input symbol')
    if mode not in ('witness', 'sham_last', 'decoy_last'):
        raise ValueError(mode)
    u,r = build(depth, relabel_seed=relabel_seed, decoy=mode=='decoy_last')
    initial = u.state()
    before_outputs = observations(u,r,depth)
    evidence=[]
    for stage,bit in enumerate(word, start=1):
        assert not u.active_pairs(), f'Unexpected activity before stage {stage}'
        prior = observations(u,r,depth)
        s_before = statuses(u,r,depth)
        if stage == 1:
            u.agents[r['payload']] = bit  # explicitly host-written first payload
            u.validate()
            prepared = u.state()
            u.connect((r['input_carrier'],0),(r['head'],0))
            contact_type = 'first_carrier_host_contact'
            packet_ids = None
        else:
            assert s_before[str(stage)]=='free', (stage,s_before)
            prepared = None
            if stage==depth and mode=='sham_last':
                # Host assembles but does NOT physically contact packet.
                msg, hg, hd = [u.new_agent(x) for x in (bit,)+PACKET_HELPERS]
                ports=[(msg,1),(msg,2),(hg,0),(hg,1),(hg,2),(hd,0),(hd,1),(hd,2)]
                for a,b in PACKET_SHAPE:u.connect(ports[a],ports[b])
                packet_ids=[msg,hg,hd]
                contact_type='sham_no_contact'
            else:
                physical_gate = r[f'gate_{stage}'] if not (stage==depth and mode=='decoy_last') else r['decoy']
                packet_ids=external_packet(u,physical_gate,bit)
                contact_type='fixed_physical_gate' if stage!=depth or mode=='witness' else 'prebuilt_decoy'
        contacted=u.state()
        assert observations(u,r,depth)==prior, 'Host directly wrote receiver observation'
        s_contact=statuses(u,r,depth)
        ev=drain(u,scheduler=scheduler,seed=seed+stage*100003,trace=trace,horizon=180)
        after=observations(u,r,depth)
        s_after=statuses(u,r,depth)
        if u.active_pairs():raise AssertionError('Nonquiescent stage')
        if any(q[0] not in u.agents for q in output_ports(r,depth)):
            raise AssertionError('An output receiver was consumed')
        native_count=u.tick-contacted['tick']
        target_changed=prior[stage-1]!=after[stage-1]
        earlier_preserved=prior[:stage-1]==after[:stage-1]
        if mode=='witness' or stage!=depth:
            if not target_changed or native_count<1 or not earlier_preserved:
                raise AssertionError(('stage causality or inheritance failure',stage,bit))
            if stage<depth:
                if s_before[str(stage+1)]!='protected' or s_contact[str(stage+1)]!='protected' or s_after[str(stage+1)]!='free':
                    raise AssertionError(('Next gate must be natively released only after current message',stage))
        else:
            if after!=prior:
                raise AssertionError('Counterfactual receiver changed')
        panel={'stage':stage,'input':bit,'contact_type':contact_type,
               'precontact_gate_status':s_before,'after_host_contact_gate_status':s_contact,
               'post_native_gate_status':s_after,
               'readout_before':prior,'readout_after':after,
               'native_rewrites':native_count,'native_changed_own_lane':target_changed,
               'earlier_lanes_preserved':earlier_preserved,
               'initially_released_next':stage<depth and s_before[str(stage+1)]=='free',
               'native_released_next':stage<depth and s_after[str(stage+1)]=='free',
               'packet_ids':packet_ids,
               'host_packet_manufacture':stage>1,
               'host_packet_contact':contact_type not in ('sham_no_contact',),
               'after_hash':digest(u.state())}
        if trace:
            panel['states']={'prepared':prepared,'contacted':contacted,'after_native':u.state()}
            panel['native_events']=ev
        evidence.append(panel)
    return {'word':''.join('G' if bit=='gamma' else 'D' for bit in word),
            'inputs':list(word), 'depth':depth, 'roles':r,'history':evidence,
            'terminal_observations':observations(u,r,depth),
            'all_receiver_survive':all(q[0] in u.agents for q in output_ports(r,depth)),
            'quiescent':not u.active_pairs(),'final_hash':digest(u.state()),
            'host_first_symbol_assignment':True,'host_all_contacts_and_packet_manufacture':True,
            **({'initial_state':initial,'final_state':u.state()} if trace else {})}


def truth(depth=4, *, scheduler='min', seed=0, relabel_seed=None, trace=False):
    rows={''.join('G' if b=='gamma' else 'D' for b in word):
          run(word,scheduler=scheduler,seed=seed,relabel_seed=relabel_seed,trace=trace)
          for word in itertools.product(SYMS,repeat=depth)}
    serialized=[json.dumps(entry['terminal_observations'],sort_keys=True) for entry in rows.values()]
    return {'depth':depth,'rows':rows,'unique_terminal_codes':len(set(serialized)),
            'all_distinct':len(set(serialized))==2**depth,
            'all_staged_native_causality':all(all(s['native_changed_own_lane'] and s['native_rewrites']>0
                                                and s['earlier_lanes_preserved'] for s in x['history'])
                                            for x in rows.values()),
            'all_next_gates_released_by_native':all(all(s['native_released_next'] and not s['initially_released_next']
                                                      for s in x['history'][:-1]) for x in rows.values()),
            'all_quiescent_and_receivers_survive':all(x['quiescent'] and x['all_receiver_survive'] for x in rows.values()),
            'fixed_stage_2_gate':len({x['roles']['gate_2'] for x in rows.values()})==1,
            'fixed_stage_3_gate':len({x['roles']['gate_3'] for x in rows.values()})==1}


def controls(depth=4):
    counts={}
    for mode in ('sham_last','decoy_last'):
        reports={''.join('G' if b=='gamma' else 'D' for b in w):run(w,mode=mode)
                 for w in itertools.product(SYMS,repeat=depth)}
        counts[mode]={'words':len(reports),'receiver_unchanged':sum(x['history'][-1]['readout_before']==x['history'][-1]['readout_after'] for x in reports.values()),
                     'native_rewrites_last':sum(x['history'][-1]['native_rewrites'] for x in reports.values()),
                     'receiver_initially_unchanged_before_native':all(x['history'][-1]['readout_before']==x['history'][-1]['readout_after'] for x in reports.values())}
    return counts


def release_screen():
    """Exhaustively enumerate a narrow fixed-geometry gate-release design family.

    A prebuilt Q is connected to stage-2 gamma T auxiliary 2. Q auxiliary i
    protects gate V gamma/delta. Third-gate output is carried by another delta
    receiver as in build(). Candidate packets have 1 or 2 helper agents,
    symbols gamma/delta, with every labeled partial matching. A family member
    succeeds only when ALL four two-message histories are causal, distinguishable
    and release the same predeclared V gate without consuming it.
    """
    counts=Counter(); witnesses=[]
    for qsym,vsym,qport in itertools.product(SYMS,SYMS,(1,2)):
        root, roles = built_world()
        q=root.new_agent(qsym);v=root.new_agent(vsym)
        root.connect((q,0),(roles['third'],2))
        root.connect((q,qport),(v,0))
        anchor=root.new_agent('delta');receiver=root.new_agent('delta');stopper=root.new_agent('gamma')
        root.connect((v,1),(anchor,0));root.connect((anchor,1),(receiver,1));root.connect((anchor,2),(stopper,0))
        first={}
        for first_bit in SYMS:
            u=Universe.from_state(root.state())
            u.agents[roles['payload']]=first_bit
            u.connect((roles['input_carrier'],0),(roles['head'],0))
            drain(u,horizon=110)
            first[first_bit]=u.state()
        for helper_n in (1,2):
            for helpers in itertools.product(SYMS,repeat=helper_n):
                for shape in pairings(2+3*helper_n):
                    counts['enumerated']+=1
                    if helper_n==2 and (2,5) in shape:
                        counts['precontact_active_skipped']+=1
                        continue
                    results={};valid=True
                    for a,b in itertools.product(SYMS,repeat=2):
                        u=Universe.from_state(first[a])
                        ids=[u.new_agent(x) for x in (b,)+helpers]
                        ports=[(ids[0],1),(ids[0],2)] + [(x,p) for x in ids[1:] for p in range(3)]
                        try:
                            for i,j in shape:u.connect(ports[i],ports[j])
                            if u.active_pairs():raise ValueError('Precontact active')
                            u.connect((ids[0],0),(roles['third'],0))
                            previous=[token(u,(roles['receiver'],2)), token(u,(roles['receiver'],1))]
                            drain(u,horizon=160)
                            now=[token(u,(roles['receiver'],2)), token(u,(roles['receiver'],1))]
                            if (u.active_pairs() or roles['receiver'] not in u.agents or v not in u.agents
                                or (v,0) in u.wires or now[0]!=previous[0] or now[1]==previous[1]):
                                valid=False;break
                            results[a+b]=now
                        except (AssertionError,ValueError,RuntimeError):valid=False;break
                    if not valid:continue
                    counts['all_four_native_releases_and_stage2_causal']+=1
                    if len({json.dumps(x,sort_keys=True) for x in results.values()})==4:
                        counts['also_four_distinct']+=1
                        if len(witnesses)<12:
                            witnesses.append({'clock_symbol':qsym,'next_gate_symbol':vsym,'clock_gate_link_port':qport,
                                              'helper_symbols':list(helpers),'packet_shape':[list(x) for x in shape],
                                              'terminal_outputs':results})
    return {'scope':'Q(gamma/delta) principal to T auxiliary2, Q auxiliary1/2 to next gate(gamma/delta) principal; later gate auxiliary1 to delta-anchor/delta-receiver; 2- or 3-agent fixed-geometry packets, gamma/delta helpers; all partial matchings except internally active helper principal pairs.',
            'counts':dict(counts),'witnesses':witnesses}


def robustness(depth=4, nrandom=24, nrelabel=32):
    cases=[('min',0,None),('max',0,None)]+[('random',i,None) for i in range(nrandom)]+[('min',0,i) for i in range(nrelabel)]
    counts=Counter();failures=[]
    for scheduler,seed,label in cases:
        counts['conditions']+=1
        try:
            t=truth(depth,scheduler=scheduler,seed=seed,relabel_seed=label)
            if all(t[k] for k in ('all_distinct','all_staged_native_causality','all_next_gates_released_by_native',
                                   'all_quiescent_and_receivers_survive','fixed_stage_2_gate','fixed_stage_3_gate')):
                counts['passed']+=1
            else:
                if len(failures)<5:failures.append({'condition':[scheduler,seed,label],'checks':{k:v for k,v in t.items() if k!='rows'}})
        except (AssertionError,RuntimeError,ValueError) as exc:
            if len(failures)<5:failures.append({'condition':[scheduler,seed,label],'error':repr(exc)})
    return {'counts':dict(counts),'failures':failures}


def replay_stage(contacted,events,expected):
    u=Universe.from_state(contacted)
    for e in events:
        if u.rewrite(*e['pair'])!=e['rule'] or digest(u.state())!=e['hash']:
            raise AssertionError('A native event failed independent replay')
    if u.state()!=expected:
        raise AssertionError('State mismatch after replay')
    return True


def report(full=True):
    depth3=truth(3,trace=True)
    depth4=truth(4,trace=True)
    data={'objective':'G-040','kernel_sha256':hashlib.sha256((ROOT/'genesis_kernel.py').read_bytes()).hexdigest(),
          'hypothesis':'Second message, using one fixed physical port, natively releases protected third gate on all four histories; finite prebuilt cascade preserves earlier bits.',
          'truth_3':depth3,'truth_4':depth4,'controls':controls(4),
          'host_provenance':{'prebuilt_lanes_and_clocks':True,'input_one_payload_assignment':True,
                             'all_physical_contacts_and_later_packet_manufacture':True,'native_rules':'Unmodified genesis_kernel.Universe.rewrite'},
          'scientific_limits':{'stage2_gate_is_one_same_physical_node_across_both_first_inputs':True,
                              'third_gate_protected_after_first_and_released_after_second':True,
                              'old_g037_selected_dock_not_used_for_second_input':True,
                              'outputs_are_distributed_and_some_principal_locked':True,
                              'finite_initial_circuit_increases_with_maximum_word_length':True,
                              'no_native_packet_manufacture_or_external_contact':True,
                              'no_spontaneous_regeneration_or_autonomous_communication':True}}
    if full:
        data.update({'truth_5_summary':{k:v for k,v in truth(5).items() if k!='rows'},
                     'truth_6_summary':{k:v for k,v in truth(6).items() if k!='rows'},
                     'truth_7_summary':{k:v for k,v in truth(7).items() if k!='rows'},
                     'truth_8_summary':{k:v for k,v in truth(8).items() if k!='rows'},
                     'truth_9_summary':{k:v for k,v in truth(9).items() if k!='rows'},
                     'second_stage_counterfactuals':second_stage_counterfactuals(),
                     'gate_release_screen':release_screen(),
                     'schedule_relabel_robustness':robustness()})
    return data



# Intentionally keep executable entry point above only for the standard report;
# the function below is also called by the independent verifier and tests.
def second_stage_counterfactuals():
    """Active decoy cannot release a third gate unless the native path is used."""
    counts=Counter()
    cases=[]
    for first,second in itertools.product(SYMS,repeat=2):
        for mode in ('sham','decoy'):
            u,r=build(3,decoy=True)
            u.agents[r['payload']]=first
            u.connect((r['input_carrier'],0),(r['head'],0))
            drain(u)
            assert statuses(u,r,3)['3']=='protected'
            initial=observations(u,r,3)
            if mode=='sham':
                msg, hg, hd=[u.new_agent(x) for x in (second,)+PACKET_HELPERS]
                ports=[(msg,1),(msg,2),(hg,0),(hg,1),(hg,2),(hd,0),(hd,1),(hd,2)]
                for i,j in PACKET_SHAPE:u.connect(ports[i],ports[j])
            else:
                external_packet(u,r['decoy'],second)
            assert observations(u,r,3)==initial
            contacted=u.state()
            drain(u)
            alive=r['gate_3'] in u.agents
            locked=alive and (r['gate_3'],0) in u.wires
            unchanged=observations(u,r,3)==initial
            if not locked or not unchanged:
                raise AssertionError('Protected third gate unexpectedly released in control')
            counts[mode+'_trials']+=1
            counts[mode+'_third_gate_remained_protected']+=int(locked)
            counts[mode+'_unchanged_readout']+=int(unchanged)
            counts[mode+'_native_rewrites']+=u.tick-contacted['tick']
            cases.append({'word':first[0].upper()+second[0].upper(),'mode':mode,
                          'protected':locked,'readout_unchanged':unchanged,
                          'native_rewrites':u.tick-contacted['tick']})
    return {'counts':dict(counts),'cases':cases}


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',default=str(ROOT/'g040_results.json'))
    p.add_argument('--quick',action='store_true')
    args=p.parse_args()
    data=report(full=not args.quick)
    Path(args.out).write_text(json.dumps(data,indent=2,sort_keys=True)+'\n')
    print(json.dumps({'depth3':{k:v for k,v in data['truth_3'].items() if k!='rows'},
                      'depth4':{k:v for k,v in data['truth_4'].items() if k!='rows'},
                      'search':data.get('gate_release_screen',{}).get('counts'),
                      'robustness':data.get('schedule_relabel_robustness',{})},indent=2))
