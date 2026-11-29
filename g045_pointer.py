"""G-045: native pointer-edge handoff with a permanent root, and strict limits.

All graph edits in the release are made by the unchanged Universe.rewrite,
EXCEPT explicitly recorded host seed construction, packet manufacture, and one
principal-principal contact per input. The host reads the pointer at root. This
is *not* a fixed-dock protocol nor an autonomously operated communication port.
"""
from __future__ import annotations
import argparse
import hashlib
import itertools
import json
from collections import Counter
from pathlib import Path
from genesis_kernel import Universe, digest
from g025_codec import pairings
from g036_selector import relabel
from g041_gate_bank import native_drain

ROOT=Path(__file__).resolve().parent
KERNEL_SHA=hashlib.sha256((ROOT/'genesis_kernel.py').read_bytes()).hexdigest()
SYMS=('gamma','delta')


def seed_chain(steps=1, *, symbol='gamma', capacity=None, fuel=None):
    """Quiescent, host-built finite chain. k handoffs require 2k+2 seed agents.

    Root auxiliary1 -> gate_0 auxiliary1. Gate_i auxiliary2 -> blocker_i
    principal. Blocker_i's routed auxiliary -> gate_(i+1) auxiliary1.
    All free gate principals are prebuilt, NOT native-born.
    """
    if not isinstance(steps,int) or steps<1:raise ValueError('steps must be positive')
    if symbol not in SYMS:raise ValueError(symbol)
    capacity=capacity if capacity is not None else max(128,6*steps+40)
    fuel=fuel if fuel is not None else max(100,6*steps+20)
    u=Universe(capacity=capacity,fuel=fuel)
    root=u.new_agent('delta')
    gates=[u.new_agent(symbol) for _ in range(steps+1)]
    blockers=[u.new_agent(symbol) for _ in range(steps)]
    roles={'root':root}
    roles.update({f'gate_{i}':g for i,g in enumerate(gates)})
    roles.update({f'blocker_{i}':q for i,q in enumerate(blockers)})
    u.connect((root,1),(gates[0],1))
    for i,q in enumerate(blockers):
        u.connect((gates[i],2),(q,0))
        u.connect((q,2 if symbol=='gamma' else 1),(gates[i+1],1))
    u.validate()
    assert not u.active_pairs()
    assert len(u.agents)==2*steps+2
    return u,roles


def pointer(u,root):
    """One-hop host dereference of *fixed* root port; not native pointer execution."""
    assert root in u.agents and u.agents[root]=='delta'
    p=u.wires.get((root,1))
    if p is None:return {'class':'free','peer':None,'ready':False}
    nid,port=p
    return {'class':'auxiliary' if port else 'principal',
            'peer':[nid,port],
            'symbol':u.agents[nid],
            'ready':port!=0 and u.agents[nid] in SYMS and (nid,0) not in u.wires}


def make_packet(u,bit,helper_symbol,shape):
    """Host builds two-agent packet, with shared shape for either input symbol.
    Noncontact packet ports: M auxiliary1, M auxiliary2, P principal,
    P auxiliary1, P auxiliary2. No host seed-side contact yet.
    """
    if bit not in SYMS or helper_symbol not in SYMS:raise ValueError('symbol')
    ids=[u.new_agent(bit),u.new_agent(helper_symbol)]
    ports=((ids[0],1),(ids[0],2),(ids[1],0),(ids[1],1),(ids[1],2))
    for i,j in shape:u.connect(ports[i],ports[j])
    assert not u.active_pairs(),'Preactivated packet is excluded'
    return ids


def canonical_shape(symbol):
    # For same-symbol annihilation, send root to helper aux1 and free the
    # blocker principal into the helper principal, triggering second rewrite.
    return ((0,2),(1,3)) if symbol=='gamma' else ((0,3),(1,2))


def one_contact(u,root,bit,*,helper_symbol,shape,trace=False,scheduler='min',seed_value=0):
    """Host contact to moving gate; native execution follows unmodified rules."""
    before=pointer(u,root)
    if not before['ready']:raise ValueError('No ready current root pointer')
    target=before['peer'][0]
    assert (target,0) not in u.wires and not u.active_pairs()
    initial=u.state() if trace else None
    ids=make_packet(u,bit,helper_symbol,shape)
    prepared=u.state() if trace else None
    assert pointer(u,root)["peer"]==before["peer"]
    u.connect((ids[0],0),(target,0))   # **HOST** contact
    contacted=u.state() if trace else None
    at_contact=pointer(u,root)
    assert at_contact["peer"]==before["peer"]
    count,events=native_drain(u,trace=trace,horizon=100,scheduler=scheduler,seed_value=seed_value)
    after=pointer(u,root)
    result={'bit':bit,'pointer_before':before,'pointer_at_contact':at_contact,'pointer_after':after,
            'host_target_resolution':target,'host_packet_ids':ids,
            'native_steps':count,'native_rules':[e['rule'] for e in events],
            'root_survives':root in u.agents,'old_gate_consumed':target not in u.agents,
            'terminal_quiescent':not u.active_pairs(),
            'root_connection_changed_by_native_only':after['peer']!=at_contact['peer'],
            'native_agent_births':u.next_id-(ids[-1]+1),
            'terminal_agents':len(u.agents),'terminal_hash':digest(u.state())}
    if trace:result.update({'initial_state':initial,'packet_prepared_state':prepared,
                            'contacted_state':contacted,'native_events':events,
                            'final_state':u.state()})
    return result


def chain_run(word,*,seed_symbol='gamma',relabel_seed=None,trace=False,scheduler='min',sched_seed=0):
    if isinstance(word,str):word=tuple({'G':'gamma','D':'delta'}[x] for x in word)
    else:word=tuple(word)
    if not word or any(s not in SYMS for s in word):raise ValueError('Binary word required')
    u,roles=seed_chain(len(word),symbol=seed_symbol)
    if relabel_seed is not None:u,roles=relabel(u,roles,relabel_seed)
    initial=u.state() if trace else None
    stages=[]
    for i,symbol in enumerate(word):
        current=pointer(u,roles['root'])
        if not current['ready']:break
        # Independent, role-based truth check. The HOST uses only root's edge.
        if current['peer'][0]!=roles[f'gate_{i}']:break
        step=one_contact(u,roles['root'],symbol,helper_symbol=seed_symbol,
                         shape=canonical_shape(seed_symbol),trace=trace,
                         scheduler=scheduler,seed_value=sched_seed+i*1009)
        expected=roles[f'gate_{i+1}']
        step['correct_next_gate']=step['pointer_after']['peer']==[expected,1]
        step['next_gate_built_in_initial_seed']=True
        stages.append(step)
        if not step['correct_next_gate']:break
    return {'word':''.join('G' if x=='gamma' else 'D' for x in word),
            'seed_symbol':seed_symbol,'accepted':len(stages),
            'pointer_handoffs':sum(t['correct_next_gate'] for t in stages),
            'completed_all':len(stages)==len(word) and all(t['correct_next_gate'] for t in stages),
            'initial_agents':2*len(word)+2,
            'native_births':sum(t['native_agent_births'] for t in stages),
            'native_rewrites':sum(t['native_steps'] for t in stages),
            'terminal_agents':len(u.agents),
            'roles':roles,'root_pointer':pointer(u,roles['root']),
            'host_packet_and_contact_per_stage':True,
            'host_dereferences_current_root_neighbor':True,
            'all_replacement_gates_preconstructed':True,
            'single_fixed_external_contact':False,
            'stages':stages,
            **({'initial_state':initial,'final_state':u.state()} if trace else {})}


def controls(*,symbol='gamma',trace=True):
    """Sham and disconnected activity do not update root; opposite input locks."""
    u,r=seed_chain(1,symbol=symbol)
    root=r['root'];base=u.state();start=pointer(u,root)
    opposite='delta' if symbol=='gamma' else 'gamma'
    s=Universe.from_state(base)
    dormant=make_packet(s,symbol,symbol,canonical_shape(symbol))
    assert not s.active_pairs()
    sham={'initial_state':base,'packet_ids':dormant,'after_host_packet_state':s.state(),
          'native_steps':0,'pointer_unchanged':pointer(s,root)==start}
    d=Universe.from_state(base)
    other=d.new_agent(symbol)
    helper=make_packet(d,symbol,symbol,canonical_shape(symbol))
    d.connect((helper[0],0),(other,0))
    decoy_contact=d.state()
    n,ev=native_drain(d,trace=True,horizon=100)
    decoy={'initial_state':base,'decoy_gate':other,'packet_ids':helper,
           'contacted_state':decoy_contact,'native_events':ev,'native_steps':n,
           'pointer_unchanged':pointer(d,root)==start,'final_state':d.state()}
    assert n==1 and decoy['pointer_unchanged']
    l=Universe.from_state(base)
    locked=one_contact(l,root,opposite,helper_symbol=symbol,
                       shape=canonical_shape(symbol),trace=True)
    assert locked['pointer_after']['class']=='principal'
    assert not locked['pointer_after']['ready']
    return {'sham':sham,'disconnected_activity':decoy,'opposite_symbol':locked}


def local_rule_table():
    """Mechanically enumerate the five rule types where fixed root aux1 is
    attached to the auxiliary of a principal-active pair participant.

    'landing' wires another consumed auxiliary to a surviving external agent,
    either to its principal, its first auxiliary, or its second auxiliary;
    or leaves it free. Mixed/erasure rules must land on newborn principal.
    """
    table=[]
    for sa,sb in (('gamma','gamma'),('delta','delta'),('gamma','delta'),
                  ('delta','gamma'),('gamma','epsilon'),('delta','epsilon')):
        for anchored_port in (1,2):
            for landing in ('free','principal','aux1','aux2'):
                u=Universe(capacity=100,fuel=100)
                root=u.new_agent('delta');a=u.new_agent(sa);b=u.new_agent(sb)
                marker=u.new_agent('gamma')
                u.connect((root,1),(a,anchored_port))
                u.connect((a,0),(b,0))
                # For equal symbols, choose the b auxiliary paired by the rule.
                if sa==sb:
                    other=3-anchored_port if sa=='gamma' else anchored_port
                    if landing!='free':
                        u.connect((b,other),(marker, {'principal':0,'aux1':1,'aux2':2}[landing]))
                before=u.state();rule=u.rewrite(a,b)
                after=pointer(u,root)
                expected={'gamma-gamma':'external','delta-delta':'external',
                          'gamma-delta':'principal','gamma-epsilon':'principal',
                          'delta-epsilon':'principal'}[rule]
                if expected=='principal':
                    assert after['class']=='principal' and not after['ready']
                else:
                    assert after['class']==('free' if landing=='free' else 'principal' if landing=='principal' else 'auxiliary')
                    if landing=='principal':assert not after['ready']
                    if landing=='aux1' or landing=='aux2':assert after['peer'][0]==marker
                table.append({'left':sa,'right':sb,'anchor_aux':anchored_port,
                              'landing':landing,'rule':rule,'pointer_class':after['class'],
                              'principal_locked':after['class']=='principal',
                              'fresh_node_endpoint':after['peer'] is not None and after['peer'][0]!=marker and after['peer'][0]!=root,
                              'after':after})
    return table


def bounded_packet_survey():
    """Complete two-agent fixed-geometry packet survey for this DIRECTLY
    adjacent gate family: 26 matchings x two helper alphabets x two gate types.
    The same packet shape is used for both gamma and delta messages. This is
    not a search of general circuits or multi-contact interfaces.
    """
    count=Counter();examples=[]
    for seed_symbol,helper in itertools.product(SYMS,repeat=2):
        for shape in pairings(5):
            branches={}
            for input_symbol in SYMS:
                u,roles=seed_chain(1,symbol=seed_symbol)
                try:
                    out=one_contact(u,roles['root'],input_symbol,helper_symbol=helper,shape=shape)
                    branches[input_symbol]=out
                except (AssertionError,RuntimeError,ValueError):
                    branches[input_symbol]=None
            count['designs']+=1
            if any(v is None for v in branches.values()):
                count['invalid_designs']+=1;continue
            count['valid_both']+=1
            if all(v['pointer_after']['class']=='auxiliary' for v in branches.values()):count['both_pointer_auxiliary']+=1
            if all(v['pointer_after']['ready'] for v in branches.values()):count['both_pointer_ready']+=1
            if all(v['pointer_after']['peer']==[roles['gate_1'],1] for v in branches.values()):count['both_handoffs']+=1
            if branches[seed_symbol]['pointer_after']['peer']==[roles['gate_1'],1]:
                count['same_symbol_handoffs']+=1
                if len(examples)<4:examples.append({'seed_symbol':seed_symbol,'helper':helper,'shape':shape,
                                                     'gamma_pointer':branches['gamma']['pointer_after'],
                                                     'delta_pointer':branches['delta']['pointer_after']})
            if branches['delta' if seed_symbol=='gamma' else 'gamma']['pointer_after']['class']=='principal':
                count['opposite_principal_lock']+=1
    return {'family':'two-agent packet, one directly anchored input gate',
            'matchings_per_helper':len(pairings(5)),
            'count':dict(count),'example_same_symbol_handoffs':examples,
            'not_general_exhaustive':True}



def binary_survey(depth=8):
    """Complete 2^depth input words for EACH fixed-unary seeded family.

    This is not an arbitrary-circuit search; it demonstrates exactly where
    opposite-symbol inputs stop the anchored gate chain.
    """
    results={}
    for seed_symbol in SYMS:
        c=Counter()
        for word in itertools.product('GD',repeat=depth):
            run=chain_run(''.join(word),seed_symbol=seed_symbol)
            c['attempted']+=1
            c['full_handoff']+=run['completed_all']
            c['principal_locked']+=run['root_pointer']['class']=='principal'
            c['never_full_handoff']+=not run['completed_all']
            c[f'hand_off_{run["pointer_handoffs"]}']+=1
        results[seed_symbol]=dict(c)
    return {'depth':depth,'per_fixed_seed':results,
            'both_initial_seeds_full_handoffs':sum(x['full_handoff'] for x in results.values())}


def invariance_survey(depth=6,renaming_seeds=12):
    """Independent relabeling and alternate scheduling on finite unary rays.
    IDs are NOT part of the pointer protocol; root's peer port is fixed at 1.
    """
    c=Counter()
    for s in SYMS:
        w=('G' if s=='gamma' else 'D')*depth
        reference=chain_run(w,seed_symbol=s)
        assert reference['completed_all']
        for seed_value in range(renaming_seeds):
            alternative=chain_run(w,seed_symbol=s,relabel_seed=seed_value)
            c['relabel_checks']+=1
            assert alternative['completed_all']
            assert alternative['native_rewrites']==reference['native_rewrites']
            assert all(x['pointer_after']['class']=='auxiliary' and x['correct_next_gate'] for x in alternative['stages'])
            c['relabel_pass']+=1
        for scheduler,seed_value in (('max',0),('random',7),('random',19)):
            alternative=chain_run(w,seed_symbol=s,scheduler=scheduler,sched_seed=seed_value)
            c['schedule_checks']+=1
            assert alternative['completed_all']
            assert alternative['native_rewrites']==reference['native_rewrites']
            assert alternative['root_pointer']==reference['root_pointer']
            c['schedule_pass']+=1
    return dict(c)


def study():
    unary_g=chain_run('G'*16,trace=True)
    unary_d=chain_run('D'*16,seed_symbol='delta',trace=True)
    assert unary_g['completed_all'] and unary_d['completed_all']
    assert unary_g['native_births']==unary_d['native_births']==0
    assert unary_g['native_rewrites']==unary_d['native_rewrites']==32
    renaming=chain_run('G'*8,relabel_seed=19,trace=True)
    assert renaming['completed_all']
    a=chain_run('G'*64)
    b=chain_run('D'*64,seed_symbol='delta')
    assert a['completed_all'] and b['completed_all']
    for i,stage in enumerate(unary_g['stages']):
        assert stage['pointer_after']['peer']==[unary_g['roles'][f'gate_{i+1}'],1]
    return {'experiment':'G-045','kernel_sha256':KERNEL_SHA,
            'verdict':'causal native pointer migration in a finite prebuilt unary relay; not autonomous fixed-dock binary routing',
            'gamma_16':unary_g,'delta_16':unary_d,'gamma_relabel_8':renaming,
            'gamma_64_summary':{k:v for k,v in a.items() if k not in ('roles','stages')},
            'delta_64_summary':{k:v for k,v in b.items() if k not in ('roles','stages')},
            'gamma_controls':controls(symbol='gamma'),
            'delta_controls':controls(symbol='delta'),
            'local_rule_table':local_rule_table(),
            'bounded_packet_survey':bounded_packet_survey(),
            'eight_message_binary_survey':binary_survey(8),
            'relabel_schedule_survey':invariance_survey(),
            'host_dereferences_pointer_for_each_input':True,
            'fixed_physical_dock_achieved':False,
            'two_symbol_reusable_service_achieved':False,
            'all_successors_preconstructed':True,
            'no_founding_rule_changes':True}

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--save',action='store_true')
    a=parser.parse_args()
    output=study()
    if a.save:(ROOT/'g045_pointer_results.json').write_text(json.dumps(output,indent=2,sort_keys=True)+'\n')
    print(json.dumps({'gamma_handoffs':output['gamma_16']['pointer_handoffs'],
                      'delta_handoffs':output['delta_16']['pointer_handoffs'],
                      'surveys':output['bounded_packet_survey']['count'],
                      'full_release_saved':a.save},indent=2,sort_keys=True))
