"""G-038: fixed-receiver terminal absorption and pre-lock packet alternatives.

The interaction-combinator founding laws in genesis_kernel.py are unchanged.
All additions of packet agents, packet contact and diagnostic control pairs
are EXTERNAL host operations. Search is bounded and cannot establish
universal impossibility. A surviving receiver auxiliary port connected to a
principal is mathematically absorbing under ONLY native rewrites.
"""
from __future__ import annotations
import argparse, hashlib, itertools, json, random
from collections import Counter
from pathlib import Path
from genesis_kernel import Universe, digest
from g016_port import token
from g019_invariants import port_class
from g036_selector import available, drain
from g037_coupling import first, truth, SYMS, ROOT as ROOT_037

ROOT=Path(__file__).resolve().parent
KERNEL_SHA='67ae1afcbac32ca8d6422c95c331dfda5bba367cda8d6d4cfd2b85b9cec1ace2'
LOCKED=('gammadelta','deltagamma')
RULE_PAIRS=(('gamma','gamma'),('delta','delta'),('gamma','delta'),('gamma','epsilon'),('delta','epsilon'),('epsilon','epsilon'))


def terminal_truth():
    t=truth(trace=True)
    rows={}
    for word,r in t['rows'].items():
        u=Universe.from_state(r['final_state']);recv=r['first_history']['roles']['receiver']
        rows[word]={'port2':token(u,(recv,2)),'port_class':port_class(u,recv,2),
                    'receiver_survives':recv in u.agents,'native_active_pairs':len(u.active_pairs()),
                    'third_dock':available(u,r['first_history']['roles']),
                    'readout_port1':token(u,(recv,1))}
    return rows


def terminal_rule_controls():
    """Externally add one isolated active pair AFTER the terminal state.
    Replay checks verify only the original native rule is applied afterwards.
    """
    t=truth(trace=True); histories=[]
    for word in LOCKED:
        row=t['rows'][word];recv=row['first_history']['roles']['receiver']
        for a,b in RULE_PAIRS:
            u=Universe.from_state(row['final_state']);original=token(u,(recv,2))
            n1=u.new_agent(a);n2=u.new_agent(b)
            u.connect((n1,0),(n2,0));initial=u.state()
            pair=u.active_pairs(); assert pair==[(n1,n2)],pair
            rule=u.rewrite(n1,n2);u.validate()
            observed=token(u,(recv,2))
            if observed!=original or recv not in u.agents:
                raise AssertionError('Surviving receiver principal-terminated port changed')
            histories.append({'word':word,'host_added_active_pair':[a,b],
                              'before_state':initial,'native_pair':[n1,n2],
                              'native_rule':rule,'after_state':u.state(),
                              'after_hash':digest(u.state()),'receiver':recv,
                              'locked_readout':original,'unchanged':True})
    return histories


def packet_trial(states,roles,helper_symbols,shape):
    """Four-agent second message; identical geometry for both input symbols.
    Ports 0,1 = input auxiliaries; 2..10 are 3 helpers' principal/aux ports.
    """
    outcome={}
    for first_bit,second_bit in itertools.product(SYMS,repeat=2):
        u=Universe.from_state(states[first_bit]);receiver=roles['receiver']
        prev=token(u,(receiver,2))
        if len(available(u,roles))!=1:return None
        packet=[u.new_agent(s) for s in (second_bit,)+tuple(helper_symbols)]
        ports=((packet[0],1),(packet[0],2),
               (packet[1],0),(packet[1],1),(packet[1],2),
               (packet[2],0),(packet[2],1),(packet[2],2),
               (packet[3],0),(packet[3],1),(packet[3],2))
        try:
            for i,j in shape:u.connect(ports[i],ports[j])
            if u.active_pairs():return None
            gate=roles[available(u,roles)[0]]
            u.connect((packet[0],0),(gate,0))
            if token(u,(receiver,2))!=prev:raise AssertionError('Host packet contact touched receiver')
            drain(u,horizon=110)
            if receiver not in u.agents or u.active_pairs():return None
        except (ValueError,RuntimeError,AssertionError):return None
        out=token(u,(receiver,2))
        outcome[first_bit+second_bit]={'token':out,'changed':out!=prev,
             'mutable':port_class(u,receiver,2)=='mutable_auxiliary',
             'third_gate':len(available(u,roles))>0}
    return outcome


def properties(out):
    if out is None:return None
    outputs=[json.dumps(v['token'],sort_keys=True) for v in out.values()]
    all_changed=all(v['changed'] for v in out.values())
    all_mutable=all(v['mutable'] for v in out.values())
    four_unique=len(set(outputs))==4
    second_distinct=all(out[a+'gamma']['token']!=out[a+'delta']['token'] for a in SYMS)
    return {'all_changed':all_changed,'all_mutable':all_mutable,'four_unique':four_unique,
            'second_distinct':second_distinct,'third_gates':sum(v['third_gate'] for v in out.values()),
            'mutables':sum(v['mutable'] for v in out.values())}


def full_search(samples_per_seed=2500,seeds=(38001,38002)):
    """Registered, reproducible bounded survey: 4-agent fixed-shape packets.
    All helper agents are arity-2 gamma/delta. Sample k=1..5 paired edges
    among 11 available auxiliary+principal ports, without replacement.
    Two independent PRNG seeds. Also all 26 extensions of baseline shape.
    """
    start={a:first(a,trace=True) for a in SYMS}
    states={a:entry['final_state'] for a,entry in start.items()}
    roles=start['gamma']['roles']
    panels=[];witnesses=[]
    baseline=((1,5),(3,6),(4,7))
    free=(0,2,8,9,10)
    extras=[()]+[((i,j),) for i,j in itertools.combinations(free,2)]
    extras += [((a,b),(c,d)) for (a,b) in itertools.combinations(free,2)
               for (c,d) in itertools.combinations(free,2)
               if (a,b)<(c,d) and len({a,b,c,d})==4]
    for name,seed,limit in [('baseline_extension',0,0)]+[(f'random_{s}',s,samples_per_seed) for s in seeds]:
        rng=random.Random(seed);counts=Counter()
        if name=='baseline_extension':
            iterable=((helper,baseline+e) for helper in itertools.product(SYMS,repeat=3) for e in extras)
        else:
            def generated():
                for _ in range(limit):
                    helper=tuple(rng.choice(SYMS) for __ in range(3))
                    allports=list(range(11));rng.shuffle(allports)
                    edges=rng.randint(1,5)
                    shape=tuple(sorted(tuple(sorted((allports[2*j],allports[2*j+1]))) for j in range(edges)))
                    yield helper,shape
            iterable=generated()
        for helper,shape in iterable:
            counts['attempts']+=1
            out=packet_trial(states,roles,helper,shape)
            prop=properties(out)
            if prop is None:continue
            counts['valid_all_four']+=1
            for k in ('all_changed','all_mutable','four_unique','second_distinct'):
                if prop[k]:counts[k]+=1
            if prop['all_changed'] and prop['four_unique']:counts['four_changed_unique']+=1
            if prop['all_mutable'] and prop['four_unique']:counts['four_mutable_unique']+=1
            if prop['all_mutable'] and prop['second_distinct']:counts['all_mutable_second_distinct']+=1
            counts['max_mutable']=max(counts['max_mutable'],prop['mutables'])
            if prop['all_changed'] and prop['four_unique'] and len(witnesses)<6:
                witnesses.append({'cohort':name,'helper':list(helper),'shape':[list(pair) for pair in shape],
                                  'properties':prop,'outputs':out})
        panels.append({'name':name,'seed':seed,'counts':dict(counts),
                       'sampling': 'all fixed-baseline extensions' if not seed else 'seeded random fixed-size partial matchings'})
    return {'panels':panels,'witnesses':witnesses,
            'scope':'A finite, non-exhaustive fixed 4-agent second-packet experiment; does not prove no alternative design exists.',
            'external_operations':'Packet construction and contact are host actions, native drain only Universe.rewrite.'}


def replay_control(item):
    u=Universe.from_state(item['before_state']);assert u.active_pairs()==[tuple(item['native_pair'])]
    assert u.rewrite(*item['native_pair'])==item['native_rule']
    assert u.state()==item['after_state'];assert digest(u.state())==item['after_hash']
    assert token(u,(item['receiver'],2))==item['locked_readout']
    return True


def report(samples_per_seed=2500):
    terminals=terminal_truth();controls=terminal_rule_controls();search=full_search(samples_per_seed)
    return {'experiment':'G-038','kernel_sha256':hashlib.sha256((ROOT/'genesis_kernel.py').read_bytes()).hexdigest(),
            'terminal_truth':terminals,'terminal_rule_controls':controls,
            'four_agent_packet_search':search,
            'conclusion':{'post_terminal_native_normalization_fixed_receiver_impossible':True,
               'reason':'A surviving receiver auxiliary port linked to a principal-terminated agent is an absorbing boundary: neither endpoint can participate in an active principal-principal pair.',
               'existing_terminal_states_quiescent':all(v['native_active_pairs']==0 for v in terminals.values()),
               'original_rules_unchanged':True,'host_contact_required':True,
               'third_native_gate_release_achieved':False,
               'scope':'Only the same surviving physical receiver auxiliary port; not a universal impossibility for alternate circuit construction or logical receivers.'}}


def verify(path,full=False):
    data=json.loads(Path(path).read_text());assert data['experiment']=='G-038'
    assert data['kernel_sha256']==KERNEL_SHA
    assert data['terminal_truth']==terminal_truth()
    assert len(data['terminal_rule_controls'])==12
    for e in data['terminal_rule_controls']:assert replay_control(e)
    evidence={'native_controls_replayed':12,'unchanged_locked_ports':12}
    if full:
        expected=report(data['four_agent_packet_search']['panels'][1]['counts']['attempts'])
        assert json.loads(json.dumps(expected))==data
        evidence['numerical_search_recomputed']=True
    return evidence

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('action',choices=('generate','verify'))
    ap.add_argument('--path',default='g038_results.json');ap.add_argument('--full',action='store_true')
    ap.add_argument('--samples',type=int,default=2500);args=ap.parse_args()
    path=ROOT/args.path
    if args.action=='generate':
        result=report(args.samples);path.write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
        print(json.dumps({'panels':result['four_agent_packet_search']['panels'],'witnesses':len(result['four_agent_packet_search']['witnesses'])},indent=2))
    else:print(json.dumps(verify(path,args.full),indent=2))


def exhaustive_helper(helper_symbols):
    """All 35,696 labeled partial matchings for one helper-symbol triple.

    No helper principals may be joined before packet contact (dormant packet).
    The scan is exhaustive ONLY within four agents with 3 gamma/delta helpers,
    fixed first-stage substrate and exactly one host contact per message.
    """
    from g025_codec import pairings
    if len(helper_symbols)!=3 or any(s not in SYMS for s in helper_symbols):raise ValueError(helper_symbols)
    starters={a:first(a,trace=True) for a in SYMS}
    states={a:starters[a]['final_state'] for a in SYMS};roles=starters['gamma']['roles']
    counts=Counter();examples=[]
    for shape in pairings(11):
        counts['shapes_total']+=1
        # These 3 are the helper principal-port indices.
        if any(a in (2,5,8) and b in (2,5,8) for a,b in shape):
            counts['packet_internally_active']+=1
            continue
        counts['dormant_shapes']+=1
        outcome=packet_trial(states,roles,helper_symbols,shape)
        prop=properties(outcome)
        if prop is None:
            counts['invalid_or_nonquiescent']+=1
            continue
        counts['valid_all_four']+=1
        for name in ('all_changed','all_mutable','four_unique','second_distinct'):
            if prop[name]:counts[name]+=1
        counts['max_mutable']=max(counts['max_mutable'],prop['mutables'])
        if prop['all_changed'] and prop['four_unique']:counts['four_changed_unique']+=1
        if prop['all_mutable'] and prop['four_unique']:counts['four_mutable_unique']+=1
        if prop['all_mutable'] and prop['second_distinct']:counts['four_mutable_second_distinct']+=1
        if prop['third_gates']:
            counts['any_third_gate']+=1
        if prop['all_mutable'] and prop['four_unique'] and len(examples)<4:
            examples.append({'helpers':list(helper_symbols),'shape':[list(x) for x in shape],
                             'properties':prop,'outputs':outcome})
    return {'helper_symbols':list(helper_symbols),'counts':dict(counts),
            'success_examples':examples,
            'scope':'Complete all labeled partial-matchings of 11 noncontact ports for one helper triple; no internal active pair before contact.'}


def relay_placement_screen():
    """All 168 distinct legal two-wire relay placements for the G-036 root.
    Each gate uses one of its two auxiliary ports; each endpoint is a
    non-gate free auxiliary port, distinct between the two relay wires.
    """
    from genesis_kernel import ARITY
    from g036_selector import build as selector_build
    from g037_coupling import truth as truth_with_relays
    u,r=selector_build()
    endpoints=[(n,p) for n,s in u.agents.items() for p in range(1,ARITY[s]+1)
               if (n,p) not in u.wires and n not in (r['primary'],r['alternate'])]
    counts=Counter();witnesses=[]
    for pg,ag in itertools.product((1,2),repeat=2):
        for a,b in itertools.permutations(endpoints,2):
            relay=(('primary',pg,*a),('alternate',ag,*b))
            counts['tested']+=1
            try:
                tr=truth_with_relays(relay=relay)
            except (ValueError,RuntimeError,AssertionError):
                counts['invalid']+=1;continue
            counts['valid']+=1
            if tr['four_unique_final_outputs']:counts['four_unique']+=1
            if tr['all_second_changed']:counts['four_changed']+=1
            if tr['four_unique_final_outputs'] and tr['all_second_changed']:
                counts['four_changed_unique']+=1
                if len(witnesses)<5:witnesses.append({'relay':[list(x) for x in relay],
                   'mutable_count':tr['mutable_count']})
            if tr['mutable_count']==4:counts['four_mutable']+=1
            if tr['mutable_count']==4 and tr['four_unique_final_outputs']:
                counts['four_mutable_unique']+=1
    return {'counts':dict(counts),'candidate_auxiliary_endpoints':[list(x) for x in endpoints],
            'witnesses':witnesses,'scope':'Two initially dormant original-gate auxiliary relay wires; 168 label-specific legal placements; same G-037 packet.'}


def generic_packet_trial(states,roles,helper_symbols,shape):
    """N-agent external packet, n-1 helper agents; output native-only drain."""
    outcome={}
    for first_bit,second_bit in itertools.product(SYMS,repeat=2):
        u=Universe.from_state(states[first_bit]);receiver=roles['receiver']
        prev=token(u,(receiver,2))
        if len(available(u,roles))!=1:return None
        packet=[u.new_agent(s) for s in (second_bit,)+tuple(helper_symbols)]
        ports=[(packet[0],1),(packet[0],2)]
        for n in packet[1:]:ports.extend([(n,0),(n,1),(n,2)])
        try:
            for i,j in shape:u.connect(ports[i],ports[j])
            if u.active_pairs():return None
            gate=roles[available(u,roles)[0]]
            u.connect((packet[0],0),(gate,0))
            if token(u,(receiver,2))!=prev:raise AssertionError('Host packet modified output')
            drain(u,horizon=120)
            if receiver not in u.agents or u.active_pairs():return None
        except (ValueError,RuntimeError,AssertionError):return None
        after=token(u,(receiver,2))
        outcome[first_bit+second_bit]={'token':after,'changed':after!=prev,
            'mutable':port_class(u,receiver,2)=='mutable_auxiliary',
            'third_gate':len(available(u,roles))>0}
    return outcome


def five_agent_sample(attempts_per_seed=10000,seeds=(38105,38106)):
    """Nonexhaustive five-agent search, independent deterministic cohorts."""
    starter={a:first(a,trace=True) for a in SYMS}
    states={a:starter[a]['final_state'] for a in SYMS}; roles=starter['gamma']['roles']
    panels=[];examples=[]
    for seed in seeds:
        rng=random.Random(seed);c=Counter()
        for _ in range(attempts_per_seed):
            c['attempts']+=1
            helper=tuple(rng.choice(SYMS) for j in range(4))
            ports=list(range(14));rng.shuffle(ports)
            k=rng.randint(1,7)
            shape=tuple(sorted(tuple(sorted((ports[2*j],ports[2*j+1]))) for j in range(k)))
            prop=properties(generic_packet_trial(states,roles,helper,shape))
            if prop is None:continue
            c['valid_all_four']+=1
            c['max_mutable']=max(c['max_mutable'],prop['mutables'])
            if prop['four_unique']:c['four_unique']+=1
            if prop['all_mutable']:c['all_mutable']+=1
            if prop['all_changed']:c['all_changed']+=1
            if prop['all_mutable'] and prop['four_unique']:
                c['all_mutable_four_unique']+=1
                if len(examples)<3:examples.append({'helper':helper,'shape':shape,'properties':prop})
            if prop['four_unique'] and prop['all_changed']:c['four_changed_unique']+=1
        panels.append({'seed':seed,'counts':dict(c)})
    return {'panels':panels,'success_examples':examples,
            'scope':'Seeded, nonexhaustive five-agent packets: four gamma/delta helper symbols, 1..7 random internal edges, no pre-contact active pair.'}
