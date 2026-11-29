"""G-042 fixed-physical-port obstruction and exhaustive bounded auxiliary probe.

A single host contact to a FREE port of a QUIESCENT net is tested. If the
fixed port is principal and a dormant message principal attaches, native
rewrite consumes the gate. If the fixed port is auxiliary, the packet cannot
make a principal/principal pair across the connection; packet-internal active
pairs can run but cannot consume a quiescent initial agent from that one edge.
An occupied surviving auxiliary port cannot accept a second contact without
non-native rewiring. If it is freed again, the original net's internal topology
has not changed (the packet leaves no persistent intrinsic record there).

The exhaustive survey is ONLY 3-agent packets with gamma/delta helpers,
all labeled partial matchings of 8 noncontact packet ports; not a universal
search for interaction combinators. Host manufactures the packet each time.
"""
from __future__ import annotations
import itertools
import json
from collections import Counter
from pathlib import Path
from genesis_kernel import Universe, digest
from g025_codec import pairings
from g041_gate_bank import native_drain
from g040_cascade import external_packet, SYMS
from g016_port import token

ROOT=Path(__file__).resolve().parent


def root_seed():
    """A nontrivial 3-agent, quiescent, connected world; root auxiliary 1 is free."""
    u=Universe(capacity=256,fuel=500)
    root=u.new_agent('delta')
    anchor=u.new_agent('gamma')
    marker=u.new_agent('delta')
    u.connect((root,0),(anchor,1))
    u.connect((root,2),(marker,1))
    u.connect((anchor,2),(marker,2))
    u.validate()
    assert not u.active_pairs() and (root,1) not in u.wires
    return u,root


def internal_seed_edges(u,original_nodes):
    return sorted((a,b) for a,b in u.wires.items() if a<b and a[0] in original_nodes and b[0] in original_nodes)


def aux_packet(symbol,helpers,shape,*,trace=False):
    """One fixed auxiliary input contact; same packet geometry for G/D."""
    if symbol not in SYMS or len(helpers)!=2 or any(s not in SYMS for s in helpers):
        raise ValueError('Expected G/D payload and two helpers')
    u,root=root_seed()
    base=u.state()
    initial_agents=set(u.agents)
    initial_seed_edges=internal_seed_edges(u,initial_agents)
    ids=[u.new_agent(s) for s in (symbol,)+tuple(helpers)]
    ports=[(ids[0],0),(ids[0],2)] + [(x,i) for x in ids[1:] for i in range(3)]
    for a,b in shape:u.connect(ports[a],ports[b])
    active_before=bool(u.active_pairs())
    u.connect((root,1),(ids[0],1))
    contact=u.state() if trace else None
    try:
        count,events=native_drain(u,horizon=45,trace=trace)
        valid=not u.active_pairs()
    except (RuntimeError,AssertionError,ValueError):
        return {'valid':False,'packet_active_before_contact':active_before}
    original_agents_preserved=all(u.agents.get(n)==typ for n,typ in dict(base['agents']).items())
    internal_unchanged=internal_seed_edges(u,initial_agents)==initial_seed_edges
    dock_free=(root,1) not in u.wires
    out={'valid':valid,'symbol':symbol,'helper_symbols':list(helpers),
         'shape':[list(x) for x in shape],
         'packet_active_before_contact':active_before,
         'native_rewrites':count,'dock_released':dock_free,
         'original_agents_preserved':original_agents_preserved,
         'seed_interior_unchanged':internal_unchanged,
         'terminal_dock_token':token(u,(root,1)),
         'root_aux_2_token':token(u,(root,2)),
         'terminal_quiescent':valid,'terminal_hash':digest(u.state())}
    if trace:out.update({'base_state':base,'contacted_state':contact,'native_events':events,
                         'final_state':u.state(),'packet_ids':ids})
    return out


def fixed_principal_control():
    # This is a genuine causal principal/principal contact, but consumes ID 1.
    u,roles=__import__('g041_gate_bank').seed()
    before=u.state()
    original_gate=roles['initial_gate']
    ids=external_packet(u,original_gate,'gamma')
    native,events=native_drain(u,trace=True)
    result={'packet_ids':ids,'native_rewrites':native,'original_gate_consumed':original_gate not in u.agents,
            'same_gate_address_can_be_reused':original_gate in u.agents and (original_gate,0) not in u.wires,
            'generated_delta_gates':len([n for n in u.agents if u.agents[n]=='delta' and (n,0) not in u.wires]),
            'initial_state':before,'native_events':events,'final_state':u.state()}
    assert result['original_gate_consumed'] and not result['same_gate_address_can_be_reused']
    return result


def fixed_aux_control():
    # All three original nodes remain intact even when packet has active pair.
    examples={}
    # Force two fixed helper principals to contact one another before docking;
    # the stimulus is therefore PRE-ACTIVE even when undocked.
    for sym in SYMS:
        examples[sym]=aux_packet(sym,('gamma','delta'),((2,5),),trace=True)
    return {'preactive':examples,'principal':fixed_principal_control()}



def repeat_aux_pulses(length=32,*,trace=False):
    """Repeated one-port G pulses; port returns free, but nothing is stored.

    This packet begins active (gamma--gamma) BEFORE external contact.
    The positive native rewrite is therefore a packet-local reaction and
    must not be interpreted as internal encoding, agency, or renewable memory.
    """
    u,root=root_seed()
    base=u.state()
    prior_internal=internal_seed_edges(u,set(u.agents))
    inputs=[]
    for step in range(length):
        before=token(u,(root,2))
        assert (root,1) not in u.wires
        msg=u.new_agent('gamma'); helper=u.new_agent('gamma')
        u.connect((msg,0),(helper,0))
        assert len(u.active_pairs())==1, 'Packet is deliberately preactive'
        u.connect((root,1),(msg,1))
        contact=u.state() if trace else None
        count,events=native_drain(u,trace=trace,horizon=20)
        assert count==1 and (root,1) not in u.wires
        assert before==token(u,(root,2))
        assert internal_seed_edges(u,{1,2,3})==prior_internal
        inputs.append({'stage':step+1,'native_rewrites':count,
                       'fixed_dock_free':True,'seed_observation_unchanged':True,
                       'packet_was_active_before_docking':True,
                       **({'contacted_state':contact,'events':events,'final_state':u.state()} if trace else {})})
    return {'pulses':length,'native_rewrites':length,'seed_agents_still_three':all(i in u.agents for i in (1,2,3)),
            'fixed_dock_reused':length>1,'seed_interior_identical':internal_seed_edges(u,{1,2,3})==prior_internal,
            'root_readout_stored_messages':False,'host_injected_preactive_packet':True,
            'stages':inputs if trace else [],
            **({'initial_state':base,'final_state':u.state()} if trace else {})}

def survey():
    counts=Counter()
    examples={'preactive_released':None,'preactive_occupied':None,'passive':None}
    two_branch_summary=Counter()
    for helpers in itertools.product(SYMS,repeat=2):
      for shape in pairings(8):
        cases={sym:aux_packet(sym,helpers,shape) for sym in SYMS}
        counts['two_branch_designs']+=1
        if not all(r['valid'] for r in cases.values()):
            counts['invalid_designs']+=1;continue
        counts['valid_two_branch_designs']+=1
        distinct_terminal_tokens=(cases['gamma']['terminal_dock_token'] != cases['delta']['terminal_dock_token'])
        both_released=all(x['dock_released'] for x in cases.values())
        if both_released:counts['both_branches_release_fixed_port']+=1
        if both_released and distinct_terminal_tokens:counts['both_released_distinct_dock_tokens']+=1
        if both_released and all(x['native_rewrites']>0 for x in cases.values()):
            counts['both_released_with_native_activity']+=1
        for sym,x in cases.items():
            counts['single_trials']+=1
            if x['packet_active_before_contact']:counts['preactive_packet_trials']+=1
            else:counts['dormant_packet_trials']+=1
            if x['native_rewrites']>0:counts['trials_native_rewrites']+=1
            if x['dock_released']:counts['trials_dock_released']+=1
            if x['native_rewrites']>0 and x['dock_released']:
                counts['active_and_released']+=1
                if examples['preactive_released'] is None:examples['preactive_released']={'helpers':helpers,'shape':shape,'symbol':sym,'trial':x}
            if x['native_rewrites']>0 and not x['dock_released'] and examples['preactive_occupied'] is None:
                examples['preactive_occupied']={'helpers':helpers,'shape':shape,'symbol':sym,'trial':x}
            if x['native_rewrites']==0 and examples['passive'] is None:
                examples['passive']={'helpers':helpers,'shape':shape,'symbol':sym,'trial':x}
            if not x['original_agents_preserved'] or not x['seed_interior_unchanged']:
                counts['seed_changed']+=1
    assert counts['two_branch_designs']==4*len(pairings(8))
    assert counts['seed_changed']==0
    assert counts['both_released_distinct_dock_tokens']==0
    return {'experiment':'G-042 auxiliary boundary enumeration',
            'contract':'single auxiliary contact to quiescent connected 3-agent seed; gamma/delta message; two gamma/delta helpers; all labeled partial matchings of eight remaining packet ports; active pairs in packet permitted and separately labeled',
            'counts':dict(counts),'examples':examples,
            'fixed_principal_control':fixed_principal_control(),
            'repeated_dock_32':repeat_aux_pulses(32,trace=True),
            'no_seed_interior_change_observed':True,
            'result_not_general_nogo_beyond_protocol':True}

if __name__=='__main__':
    outcome=survey()
    (ROOT/'g042_boundary_results.json').write_text(json.dumps(outcome,indent=2,sort_keys=True)+'\n')
    print(json.dumps(outcome['counts'],indent=2,sort_keys=True))
