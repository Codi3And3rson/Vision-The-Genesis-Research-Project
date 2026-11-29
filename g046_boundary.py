"""G-046: strict persistent-port no-go checks under unchanged interaction-combinator laws.

This experiment distinguishes physical port identity, host-side contact, and a
natively moved logical pointer. The survey is deliberately finite. The general
stable-boundary lemma is argued separately in the report, not inferred from
missing solutions in this bounded enumeration.
"""
from __future__ import annotations

import argparse
import hashlib
import itertools
import json
from collections import Counter
from pathlib import Path
from functools import lru_cache

from genesis_kernel import Universe, ARITY, digest
from g025_codec import pairings
from g041_gate_bank import native_drain
from g016_port import token

ROOT = Path(__file__).resolve().parent
KERNEL_SHA = hashlib.sha256((ROOT / 'genesis_kernel.py').read_bytes()).hexdigest()
SYMS = ('gamma', 'delta')
TWO = pairings(7)
ONE = pairings(8)


def seed(mode: str):
    """Connected quiescent three-agent core, with immutable named dock ports."""
    u = Universe(capacity=128, fuel=128)
    r, bridge, register = [u.new_agent(x) for x in ('delta', 'gamma', 'delta')]
    if mode == 'one_aux':
        u.connect((r, 0), (bridge, 1))
        u.connect((r, 2), (register, 1))
        u.connect((bridge, 0), (register, 2))
        docks = ((r, 1),)
    elif mode == 'one_principal':
        u.connect((r, 1), (bridge, 1))
        u.connect((r, 2), (register, 1))
        u.connect((bridge, 0), (register, 2))
        docks = ((r, 0),)
    elif mode == 'two_aux_same':
        u.connect((r, 0), (bridge, 1))
        u.connect((bridge, 0), (register, 2))
        u.connect((bridge, 2), (register, 1))
        docks = ((r, 1), (r, 2))
    elif mode == 'two_aux_split':
        u.connect((r, 0), (bridge, 1))
        u.connect((bridge, 0), (register, 2))
        u.connect((r, 2), (bridge, 2))
        docks = ((r, 1), (register, 1))
    elif mode == 'mixed':
        u.connect((r, 0), (bridge, 1))
        u.connect((r, 2), (register, 1))
        u.connect((bridge, 0), (register, 2))
        docks = ((r, 1), (register, 0))
    elif mode == 'two_principal':
        u.connect((r, 1), (bridge, 1))
        u.connect((r, 2), (register, 1))
        u.connect((bridge, 0), (register, 2))
        docks = ((r, 0), (register, 0))
    else:
        raise ValueError(mode)
    assert not u.active_pairs()
    assert all(p not in u.wires for p in docks)
    u.validate()
    return u, {'root': r, 'bridge': bridge, 'register': register, 'docks': docks}


def seed_core(u: Universe, docks):
    """Only original seed agents, symbols and original non-dock port edges."""
    protected = [ (n,i) for n in (1,2,3) if n in u.agents
                  for i in range(ARITY[u.agents[n]]+1) if (n,i) not in docks ]
    return {'symbols': [(n,u.agents.get(n)) for n in (1,2,3)],
            'edges': [(list(p),list(u.wires[p]) if p in u.wires else None)
                      for p in protected]}


@lru_cache(maxsize=None)
def shape_family(mode: str, variant: str, helper_symbols=('gamma','gamma')):
    """Packet port placements are independent of gamma/delta input choice."""
    if len(helper_symbols)!=2: raise ValueError('Two helpers required')
    # The first packet agent is the payload. Both data symbols have arity 2.
    if mode in ('one_aux','one_principal'):
        source = (0,) if variant == 'principal' else (1,)
    elif variant == 'two_aux':
        source = (1,2)
    elif variant == 'mixed':
        source = (1,0)
    else: raise ValueError(variant)
    port_ids = [(0,i) for i in (0,1,2) if i not in source]
    port_ids += [(j,i) for j,s in enumerate(helper_symbols,start=1)
                 for i in range(ARITY[s]+1)]
    return source, port_ids, pairings(len(port_ids))


def attach(u, spec, bit, helpers, shape, variant):
    """Only permitted host operations: create a packet, wire it internally, attach docks."""
    ids = [u.new_agent(x) for x in (bit,)+tuple(helpers)]
    source, remaining, _ = shape_family(spec['mode'], variant, helpers)
    mapping = [(ids[j],port) for j,port in remaining]
    for i,j in shape: u.connect(mapping[i],mapping[j])
    preactive = bool(u.active_pairs())
    contacts = []
    for port,owner_port in zip(spec['docks'], source):
        dest = (ids[0],owner_port)
        u.connect(port,dest)
        contacts.append([list(port),list(dest)])
    return {'ids':ids,'contacts':contacts,'preactivated':preactive}


def trial(mode,variant,bit,helpers,shape,*,trace=False,horizon=32):
    u, spec = seed(mode)
    spec['mode'] = mode
    orig = u.state() if trace else None
    original_core = seed_core(u,spec['docks'])
    packet = attach(u,spec,bit,helpers,shape,variant)
    at_contact = u.state() if trace else None
    started_active = bool(u.active_pairs())
    valid = True
    events=[]
    try:
        steps,events = native_drain(u,trace=trace,horizon=horizon)
    except (RuntimeError,ValueError,AssertionError):
        valid=False
        steps=-1
    survived = all(n in u.agents for n in (1,2,3))
    dock_survived = all(p[0] in u.agents for p in spec['docks'])
    ready = dock_survived and all(p not in u.wires for p in spec['docks'])
    core_unchanged = seed_core(u,spec['docks'])==original_core
    # The entire untouched non-dock core includes each predeclared register port.
    prebuilt_register_untouched = all(
        u.wires.get((spec['register'],i)) == expected
        for i in (1,2) if (spec['register'],i) not in spec['docks']
        for expected in (next((tuple(peer) if peer is not None else None
                    for p,peer in original_core['edges'] if p==[spec['register'],i]),None),)
    ) if spec['register'] in u.agents else False
    # Ignore direct dock observations: attaching different symbols is *not* decoding.
    out = {'valid':valid,'mode':mode,'variant':variant,'bit':bit,
           'helpers':list(helpers),'shape':[list(e) for e in shape],
           'packet_preactivated':packet['preactivated'],
           'active_at_contact':started_active,
           'native_rewrites':steps,'seed_agents_survive':survived,
           'dock_owners_survive':dock_survived,
           'same_physical_docks_free':ready,
           'original_non_dock_seed_core_unchanged':core_unchanged,
           'original_register_unchanged':prebuilt_register_untouched,
           'any_original_agent_consumed':not survived,
           'native_rewrites_in_seed_core':not core_unchanged,
           'dock_spliced':len(spec['docks'])==2 and u.wires.get(spec['docks'][0])==spec['docks'][1],
           'terminal_state_hash':digest(u.state())}
    if trace:
        out.update({'initial_state':orig,'packet':packet,'contacted_state':at_contact,
                    'native_events':events,'final_state':u.state()})
    return out


def cohorts(full=True):
    # Enumerate all labeled partial matchings for three arity-two packet agents.
    # G/D packet payload is varied while the internal topology is identical.
    configs=(('one_aux','principal'), ('one_aux','aux'),
             ('one_principal','principal'), ('one_principal','aux'),
             ('two_aux_same','two_aux'), ('two_aux_split','two_aux'),
             ('mixed','mixed'),('two_principal','mixed'))
    summary={}
    examples={}
    for mode,variant in configs:
        c=Counter();samples={}
        for helpers in itertools.product(SYMS,repeat=2):
            source,positions,shapes=shape_family(mode,variant,helpers)
            if not full:shapes=shapes[:12]
            for shape in shapes:
                p={bit:trial(mode,variant,bit,helpers,shape) for bit in SYMS}
                c['two_symbol_packet_designs']+=1
                if all(x['valid'] for x in p.values()):c['valid_two_symbol_designs']+=1
                for b,x in p.items():
                    c['single_symbol_trials']+=1
                    if x['valid']:c['valid_single_symbol_trials']+=1
                    if x['packet_preactivated']:c['preactivated_packet_trials']+=1
                    if x['native_rewrites']>0:c['native_active_trials']+=1
                    if x['same_physical_docks_free']:c['ready_again_trials']+=1
                    if x['dock_spliced']:c['native_splices']+=1
                    if x['any_original_agent_consumed']:c['core_consumption_trials']+=1
                    if x['native_rewrites_in_seed_core']:c['core_changed_trials']+=1
                    if x['valid'] and x['dock_owners_survive'] and not x['original_non_dock_seed_core_unchanged']:
                        c['counterexamples_to_stable_core']+=1
                    if x['valid'] and x['same_physical_docks_free'] and not x['original_non_dock_seed_core_unchanged']:
                        c['false_reusable_seed_state_changes']+=1
                    for key,pred in (('internal_activity',x['native_rewrites']>0 and x['packet_preactivated']),
                                     ('splicing',x['dock_spliced']),
                                     ('consumption',x['any_original_agent_consumed']),
                                     ('released',x['same_physical_docks_free'] and x['native_rewrites']>0)):
                        if pred and key not in samples:
                            samples[key]={'bit':b,'helpers':list(helpers),'shape':shape}
                if all(x['valid'] and x['same_physical_docks_free'] and
                       x['native_rewrites']>0 and not x['original_non_dock_seed_core_unchanged']
                       for x in p.values()):
                    c['strict_binary_service_candidates']+=1
        label=f'{mode}/{variant}'
        summary[label]=dict(c)
        examples[label]=samples
    return {'configs':len(configs),'complete_family':full,'cohorts':summary,
            'samples':examples,'total_designs':sum(x['two_symbol_packet_designs'] for x in summary.values()),
            'total_trials':sum(x['single_symbol_trials'] for x in summary.values()),
            'strict_binary_services':sum(x.get('strict_binary_service_candidates',0) for x in summary.values()),
            'counterexamples_to_stable_core':sum(x.get('counterexamples_to_stable_core',0) for x in summary.values()),
            'founding_kernel_changed':False}


def witnesses(index):
    samples=index['samples'];selected={}
    for group,items in samples.items():
        mode,variant=group.split('/')
        for key,data in items.items():
            if key in ('released','splicing','consumption','internal_activity') and (key not in selected or len(selected)<4):
                selected[key]=trial(mode,variant,data['bit'],tuple(data['helpers']),
                                    tuple(data['shape']),trace=True)
    return selected


def contrast_with_moving_gate():
    """G-045 success is not fixed-contact: its first gate is consumed."""
    from g045_binary_pointer import build,packet,root_target,read_bit
    u,roles=build(2)
    original=u.state();old=root_target(u,roles['root'])
    ids=packet(u,'gamma');u.connect((ids[0],0),(old,0))
    rewrites,_=native_drain(u,horizon=12)
    next_id=root_target(u,roles['root'])
    assert rewrites==3 and old not in u.agents and next_id!=old
    assert read_bit(u,roles['register_0'])=='G'
    return {'initial_state':original,'old_gate_id':old,'old_gate_was_consumed':True,
            'next_gate_id':next_id,'host_must_change_contact_target':True,
            'first_bit_recorded':'G','native_rewrites':rewrites,
            'reusing_original_physical_port_possible':False}


def ambient_clock_controls():
    """An active seed-side clock changes the seed, but independently of input."""
    base, spec = seed('one_aux')
    # An intentionally preactivated, seeded gamma-gamma active pair.
    a,b = base.new_agent('gamma'),base.new_agent('gamma')
    base.connect((a,0),(b,0))
    base.connect((a,1),(spec['bridge'],2))
    base.connect((b,2),(spec['register'],0))
    before=base.state()
    assert base.active_pairs()==[(a,b)]
    cases={}
    for symbol in ('none','gamma','delta'):
        u=Universe.from_state(before)
        packet=None
        if symbol!='none':
            info=dict(spec,mode='one_aux')
            packet=attach(u,info,symbol,('gamma','gamma'),(),variant='aux')
        contacted=u.state()
        n,events=native_drain(u,trace=True,horizon=10)
        assert n==1 and (spec['bridge'],2) in u.wires
        cases[symbol]={'packet':packet,'initial_state':before,'contacted_state':contacted,
                       'native_rewrites':n,'native_events':events,'final_state':u.state(),
                       'core_after':seed_core(u,spec['docks']),
                       'register_principal':token(u,(spec['register'],0))}
    assert cases['none']['core_after']==cases['gamma']['core_after']==cases['delta']['core_after']
    return {'cases':cases,'preactivated_clock_changes_seed_independently_of_input':True,
            'fixed_dock':list(spec['docks'][0]),'genuinely_input_dependent_seed_change':False}


def repeat_unary_activity(length=64,*,trace=True):
    """Native events and a repeatedly free fixed dock, but no stored symbols."""
    u,spec=seed('two_aux_same');start=u.state();before=seed_core(u,spec['docks'])
    info=dict(spec,mode='two_aux_same')
    stages=[]
    for k in range(length):
        assert all(p not in u.wires for p in spec['docks'])
        p=attach(u,info,'gamma',('gamma','gamma'),((0,1),),'two_aux')
        contact=u.state() if trace else None
        n,events=native_drain(u,trace=trace,horizon=8)
        assert n==1 and seed_core(u,spec['docks'])==before
        assert all(p not in u.wires for p in spec['docks'])
        stages.append({'stage':k+1,'native_rewrites':n,'packet':p,
                       **({'contacted_state':contact,'events':events,'final_state':u.state()} if trace else {})})
    return {'length':length,'native_rewrites':length,'initial_state':start,
            'original_core_retained':True,'full_two_symbol_protocol':False,
            'same_original_physical_docks':True,'stages':stages,'final_state':u.state()}


def study(full=True):
    survey=cohorts(full=full)
    return {'experiment':'G-046 fixed-port noninterference',
            'kernel_sha256':KERNEL_SHA,'scope':'same original physical port(s), fixed agent IDs, pre-contact quiescent core',
            'survey':survey,'witnesses':witnesses(survey),
            'moving_gate_contrast':contrast_with_moving_gate(),
            'ambient_clock_controls':ambient_clock_controls(),
            'repeated_fixed_port_activity':repeat_unary_activity(),
            'stable_port_binary_native_memory':False,
            'host_free_autonomous_fixed_boundary':False,
            'abstract_logical_dock_outside_kernel':True}

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--save',action='store_true');p.add_argument('--sample',action='store_true')
    args=p.parse_args();out=study(full=not args.sample)
    if args.save:(ROOT/'g046_boundary_results.json').write_text(json.dumps(out,sort_keys=True,indent=2)+'\n')
    print(json.dumps({'designs':out['survey']['total_designs'],'trials':out['survey']['total_trials'],
           'strict_binary_services':out['survey']['strict_binary_services'],
           'counterexamples':out['survey']['counterexamples_to_stable_core'],
           'witnesses':list(out['witnesses'])},indent=2))
