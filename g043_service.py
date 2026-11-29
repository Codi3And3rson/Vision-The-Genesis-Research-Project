"""G-043: fixed two-contact boundary experiments with original Genesis rules.

Contracts are deliberately narrow. A fixed dock names TWO physical ports on
initial agents. No host inspection, renaming, disconnection or reconnection is
allowed. At each stage a uniform external packet may connect to BOTH free
ports. Quiescent seed experiments examine auxiliary/auxiliary and
auxiliary/principal configurations; active-service controls test why an
unrelated internal clock is not evidence of signal processing.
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
from g025_codec import pairings
from g041_gate_bank import native_drain

ROOT = Path(__file__).resolve().parent
KERNEL_SHA = hashlib.sha256((ROOT / 'genesis_kernel.py').read_bytes()).hexdigest()
SYMS = ('gamma', 'delta')
SHAPES = pairings(7)


def quiescent_seed(mode: str):
    """Three connected quiescent agents; same initial IDs for every trial."""
    u = Universe(capacity=128, fuel=256)
    root = u.new_agent('delta')
    anchor = u.new_agent('gamma')
    marker = u.new_agent('delta')
    u.connect((root, 0), (anchor, 1))
    if mode == 'two_aux_root':
        u.connect((anchor, 0), (marker, 2))
        ports = ((root, 1), (root, 2))
    elif mode == 'two_aux_distinct':
        u.connect((anchor, 0), (marker, 2))
        ports = ((root, 1), (marker, 1))
    elif mode == 'aux_and_principal':
        u.connect((root, 2), (marker, 1))
        u.connect((anchor, 2), (marker, 2))
        ports = ((root, 1), (marker, 0))
    else:
        raise ValueError(mode)
    assert not u.active_pairs()
    assert all(p not in u.wires for p in ports)
    u.validate()
    return u, {'root': root, 'anchor': anchor, 'marker': marker, 'ports': ports}


def original_seed_edges(u, initial_ids=(1,2,3)):
    initial_ids = set(initial_ids)
    return sorted((a,b) for a,b in u.wires.items()
                  if a < b and a[0] in initial_ids and b[0] in initial_ids)


def packet_contact(u, ports, symbol, helpers, shape, *, mode):
    """Exactly TWO host contact edges, no other host-side graph mutation.

    Same shape is used regardless of gamma/delta payload. Mixed protocol
    contacts marker principal with payload principal. Aux protocols contact
    both through payload auxiliaries. The unused payload port plus both
    helper-agent port triples make 7 candidate internal ports.
    """
    if symbol not in SYMS or len(helpers)!=2 or any(s not in SYMS for s in helpers):
        raise ValueError('Invalid packet alphabet')
    ids = [u.new_agent(s) for s in (symbol,) + tuple(helpers)]
    if mode == 'aux_and_principal':
        internal = [(ids[0], 2)]
        attachments = ((ports[0], (ids[0], 1)), (ports[1], (ids[0], 0)))
    else:
        internal = [(ids[0], 0)]
        attachments = ((ports[0], (ids[0], 1)), (ports[1], (ids[0], 2)))
    internal.extend((n,i) for n in ids[1:] for i in range(3))
    for a,b in shape:
        u.connect(internal[a], internal[b])
    packet_preactive = bool(u.active_pairs())
    for a,b in attachments:
        u.connect(a,b)
    return {'packet_ids': ids, 'packet_preactive': packet_preactive,
            'host_contacts': [[list(a),list(b)] for a,b in attachments]}


def trial(mode, symbol, helpers, shape, *, trace=False, horizon=40):
    u, spec = quiescent_seed(mode)
    base = u.state() if trace else None
    seed_edges = original_seed_edges(u)
    before = token(u, (spec['root'],2))
    packet = packet_contact(u,spec['ports'],symbol,helpers,shape,mode=mode)
    triggered_at_contact = bool(u.active_pairs()) and not packet['packet_preactive']
    after_contact = token(u, (spec['root'],2))
    contact = u.state() if trace else None
    try:
        steps,events = native_drain(u,horizon=horizon,trace=trace)
        if u.active_pairs():
            raise AssertionError('Nonquiescent')
        valid = True
    except (RuntimeError,ValueError,AssertionError):
        valid = False
        steps,events = 0,[]
    orig_survived = all(n in u.agents for n in (1,2,3))
    seed_edges_unchanged = orig_survived and original_seed_edges(u)==seed_edges
    both_free = all(p not in u.wires for p in spec['ports'])
    pair_native_spliced = u.wires.get(spec['ports'][0])==spec['ports'][1]
    original_edges_retained = all(u.wires.get(a)==b for a,b in seed_edges)
    readout = token(u,(spec['root'],2))
    result = {'valid':valid,'mode':mode,'symbol':symbol,'helpers':list(helpers),
              'shape':[[a,b] for a,b in shape],
              'packet_preactive':packet['packet_preactive'],
              'contact_created_first_active_pair':triggered_at_contact,
              'native_rewrites':steps, 'original_agents_survive':orig_survived,
              'original_seed_edges_unchanged':seed_edges_unchanged,
              'original_seed_edges_retained':original_edges_retained,
              'fixed_ports_native_spliced_together':pair_native_spliced,
              'fixed_two_contact_interface_free':both_free,
              'marker_original_principal_survived':spec['marker'] in u.agents,
              'root_survived':spec['root'] in u.agents,
              'root_readout_changed':readout!=before,
              'root_readout_changed_by_host_contact':after_contact!=before,
              'root_readout_changed_by_native_rewrites':readout!=after_contact,
              'root_readout_at_contact':after_contact,
              'root_readout':readout,
              'root_principal_readout':token(u,(spec['root'],0)),
              'ports_after':[token(u,p) for p in spec['ports']],
              'quiescent':valid,
              'terminal_hash':digest(u.state())}
    if trace:
        result.update({'initial_state':base,'packet':packet,
                       'contacted_state':contact,'native_events':events,
                       'final_state':u.state()})
    return result


def survey(*,limit_shapes=None):
    shapes = SHAPES if limit_shapes is None else SHAPES[:limit_shapes]
    modes = ('two_aux_root','two_aux_distinct','aux_and_principal')
    summaries={}
    examples={}
    for mode in modes:
        c=Counter(); example={}
        for helpers in itertools.product(SYMS,repeat=2):
            for shape in shapes:
                pair = {s:trial(mode,s,helpers,shape) for s in SYMS}
                c['two_symbol_designs']+=1
                if not all(t['valid'] for t in pair.values()):
                    c['invalid_designs']+=1
                    continue
                c['valid_designs']+=1
                if all(t['native_rewrites']>0 for t in pair.values()):
                    c['both_branches_native_activity']+=1
                if all(t['fixed_two_contact_interface_free'] for t in pair.values()):
                    c['both_branches_full_dock_release']+=1
                if pair['gamma']['root_readout']!=pair['delta']['root_readout']:
                    c['distinguishable_root_readouts']+=1
                if all(t['root_readout_changed'] for t in pair.values()):
                    c['both_branches_root_readout_change']+=1
                if all(t['root_readout_changed_by_native_rewrites'] for t in pair.values()):
                    c['both_branches_native_root_readout_change']+=1
                    if pair['gamma']['root_readout']!=pair['delta']['root_readout']:
                        c['both_branches_native_readout_change_and_distinct']+=1
                if all(t['original_seed_edges_retained'] for t in pair.values()):
                    c['both_branches_old_seed_edges_retained']+=1
                if all(t['original_agents_survive'] and t['original_seed_edges_unchanged'] for t in pair.values()):
                    c['both_branches_seed_intact']+=1
                if all(t['root_readout_changed'] and t['fixed_two_contact_interface_free']
                       and t['original_agents_survive'] for t in pair.values()):
                    c['candidate_fixed_two_port_reusable_decoder']+=1
                for s,t in pair.items():
                    c['valid_single_trials']+=1
                    if t['packet_preactive']:c['preactivated_trials']+=1
                    if t['contact_created_first_active_pair']:c['contact_activated_trials']+=1
                    if t['native_rewrites']:c['trials_with_native_rewrites']+=1
                    if t['root_readout_changed']:c['trials_changing_root_readout']+=1
                    if t['root_readout_changed_by_host_contact']:c['trials_host_contact_changes_root_readout']+=1
                    if t['root_readout_changed_by_native_rewrites']:c['trials_native_changes_root_readout']+=1
                    if t['fixed_ports_native_spliced_together']:c['trials_natively_splicing_fixed_ports']+=1
                    if not t['original_agents_survive']:c['trials_consuming_original_agent']+=1
                    if not t['original_seed_edges_unchanged']:c['trials_changing_original_seed_edges']+=1
                    if t['fixed_two_contact_interface_free']:c['trials_freeing_two_ports']+=1
                if 'changed' not in example and any(t['root_readout_changed'] for t in pair.values()):
                    example['changed']={'helpers':list(helpers),'shape':shape,'gamma':pair['gamma'],'delta':pair['delta']}
                if 'native' not in example and any(t['native_rewrites']>0 for t in pair.values()):
                    example['native']={'helpers':list(helpers),'shape':shape,'gamma':pair['gamma'],'delta':pair['delta']}
                if 'spliced' not in example and any(t['fixed_ports_native_spliced_together'] for t in pair.values()):
                    example['spliced']={'helpers':list(helpers),'shape':shape,'gamma':pair['gamma'],'delta':pair['delta']}
                if 'released' not in example and all(t['fixed_two_contact_interface_free'] for t in pair.values()):
                    example['released']={'helpers':list(helpers),'shape':shape,'gamma':pair['gamma'],'delta':pair['delta']}
        summaries[mode]=dict(c)
        examples[mode]=example
        assert c['two_symbol_designs']==4*len(shapes)
        if mode != 'aux_and_principal':
            assert c.get('trials_consuming_original_agent',0)==0
            assert c.get('contact_activated_trials',0)==0
            assert c.get('both_branches_full_dock_release',0)==0
            # Packet-local rewrites CAN splice two pre-existing auxiliary ports
            # together, even though no original agent is consumed.
            assert c.get('candidate_fixed_two_port_reusable_decoder',0)==0
            assert c.get('both_branches_old_seed_edges_retained',0)==c['valid_designs']
        else:
            assert c.get('candidate_fixed_two_port_reusable_decoder',0)==0
            assert c.get('contact_activated_trials',0)+c.get('preactivated_trials',0)==2*c['valid_designs']
    return {'experiment':'G-043','kernel_sha256':KERNEL_SHA,
            'contract':'Two physical contacts, three-agent quiescent connected seed, one payload gamma/delta plus two fixed gamma/delta helpers, all labeled partial matchings of 7 packet ports. Single immutable geometry used for both input symbols. Inputs host-built, kernel rules unchanged.',
            'partial_matching_shapes':len(shapes),
            'helper_symbol_pairs':4,
            'two_symbol_designs_total':sum(s['two_symbol_designs'] for s in summaries.values()),
            'summaries':summaries,'example_summaries':examples,
            'full_reusable_native_interface_found':False,
            'not_an_exhaustive_search_of_all_interaction_nets':True}


def active_seed():
    """Connected active clock; stable root is not a computational mediator."""
    u=Universe(capacity=128,fuel=128)
    root=u.new_agent('delta')
    anchor=u.new_agent('gamma')
    clock1=u.new_agent('delta')
    clock2=u.new_agent('delta')
    u.connect((root,0),(anchor,1))
    u.connect((anchor,2),(clock1,1))
    u.connect((clock1,0),(clock2,0))
    u.validate()
    assert u.active_pairs()==[(clock1,clock2)]
    return u, ((root,1),(root,2)), root


def active_counterfactual(symbol=None, *, trace=True):
    """Run same native service with/without payload; reject independent clock as decoding."""
    u,ports,root=active_seed()
    initial=u.state()
    packet=None
    if symbol is not None:
        # Both fixed contacts attach to msg auxiliaries; packet helper pair
        # supplies independent native activity but cannot communicate via R.
        packet=packet_contact(u,ports,symbol,('gamma','gamma'),((1,4),),mode='two_aux_root')
    contact=u.state()
    count,events=native_drain(u,horizon=30,trace=trace)
    assert root in u.agents and not u.active_pairs()
    result={'input':symbol or 'sham','native_rewrites':count,
            'root_principal_readout':token(u,(root,0)),
            'root_survives':root in u.agents,'quiescent':not u.active_pairs(),
            'original_active_pair_consumed':3 not in u.agents and 4 not in u.agents,
            'packet_active_before_contact':bool(packet and packet['packet_preactive'])}
    if trace:result.update({'initial_state':initial,'packet':packet,
                            'contacted_state':contact,'native_events':events,'final_state':u.state()})
    return result


def active_controls():
    cases={s:active_counterfactual(s) for s in (None,)+SYMS}
    reads=[x['root_principal_readout'] for x in cases.values()]
    assert reads[0]==reads[1]==reads[2]
    assert cases[None]['native_rewrites']==1
    assert cases['gamma']['native_rewrites']==2
    assert cases['delta']['native_rewrites']==2
    return {'cases':{'sham':cases[None], 'gamma':cases['gamma'], 'delta':cases['delta']},
            'internal_clock_is_independent_of_input':True,
            'three_root_principal_readouts_identical':True,
            'positive_rewrites_do_not_imply_message_processing':True}


def packet_only_control():
    """Original packet has native activity even without any host contact."""
    u,spec=quiescent_seed('two_aux_root')
    base=u.state()
    msg,helper_a,helper_b=[u.new_agent(x) for x in ('gamma','gamma','gamma')]
    u.connect((helper_a,0),(helper_b,0))
    assert u.active_pairs()==[(helper_a,helper_b)]
    contact=u.state()
    count,events=native_drain(u,trace=True)
    return {'initial_state':base,'contacted_state':contact,
            'native_events':events,'final_state':u.state(),
            'native_rewrites_without_any_contact':count,
            'original_seed_edges_unchanged':original_seed_edges(u)==original_seed_edges(Universe.from_state(base)),
            'root_port_1_free':(1,1) not in u.wires,
            'root_port_2_free':(1,2) not in u.wires}


def repeat_two_aux_pulses(length=32, *, trace=True):
    """Repeat exact two-contact gamma stimulus with native activity but no seed memory."""
    if length<1:raise ValueError('Positive pulse count required')
    u,spec=quiescent_seed('two_aux_root')
    initial=u.state()
    seed_edges=original_seed_edges(u)
    logs=[];total=0
    for stage in range(length):
        assert all(p not in u.wires for p in spec['ports'])
        packet=packet_contact(u,spec['ports'],'gamma',('gamma','gamma'),
                              ((0,1),),mode='two_aux_root')
        assert packet['packet_preactive']
        contacted=u.state() if trace else None
        steps,events=native_drain(u,trace=trace,horizon=8)
        assert steps==1 and not u.active_pairs()
        assert all(p not in u.wires for p in spec['ports'])
        assert original_seed_edges(u)==seed_edges
        assert all(u.agents.get(n)==typ for n,typ in ((1,'delta'),(2,'gamma'),(3,'delta')))
        total+=steps
        item={'stage':stage+1,'native_rewrites':steps,'fixed_contacts_return_free':True,
              'original_seed_interior_unchanged':True,
              'packet_preactivated_before_host_contact':True}
        if trace:item.update({'packet':packet,'contacted_state':contacted,
                              'native_events':events,'final_state':u.state()})
        logs.append(item)
    return {'pulses':length,'total_native_rewrites':total,'initial_state':initial,
            'same_two_physical_ports_reused':True,
            'intrinsic_seed_memory_updated':False,
            'repeated_gamma_only_not_two_symbol_service':True,
            'stages':logs,'final_state':u.state()}


def witness_trials():
    # Fixed, prior-to-experiment witness geometries, each fully archived.
    return {'aux_active':trial('two_aux_root','gamma',('gamma','gamma'),((1,4),),trace=True),
            'aux_delta':trial('two_aux_root','delta',('gamma','gamma'),((1,4),),trace=True),
            'mixed_gamma':trial('aux_and_principal','gamma',('gamma','gamma'),(),trace=True),
            'mixed_delta':trial('aux_and_principal','delta',('gamma','gamma'),(),trace=True),
            'distinct_aux_gamma':trial('two_aux_distinct','gamma',('gamma','gamma'),((1,4),),trace=True),
            'spliced_gamma':trial('two_aux_root','gamma',('gamma','gamma'),((0,1),(2,3)),trace=True),
            'spliced_delta':trial('two_aux_root','delta',('gamma','gamma'),((0,1),(2,3)),trace=True)}


def study():
    data=survey()
    data['witnesses']=witness_trials()
    data['nonquiescent_clock_control']=active_controls()
    data['packet_only_sham']=packet_only_control()
    data['repeated_two_aux_32']=repeat_two_aux_pulses()
    return data

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--output',default='g043_service_results.json')
    a=parser.parse_args()
    outcome=study()
    (ROOT/a.output).write_text(json.dumps(outcome,indent=2,sort_keys=True)+'\n')
    print(json.dumps({'designs':outcome['two_symbol_designs_total'],'summaries':outcome['summaries']},indent=2))
