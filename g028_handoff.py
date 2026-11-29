"""G-028: controlled output-preserving handoff search.

DOES NOT claim a two-message universal channel. First-stage decoder comes from
G-027; the second packet connects to one design-time-selected node that is
present, with the same native symbol, after either first input. We do not
change the six founding rewrite rules. The second contact is a *relaxed*
interface: its node is designated at circuit construction, and is not necessarily
newly exposed at a spatial dock. Search every partial matching of a fixed
three-agent packet family and retain all negative results.
"""
from __future__ import annotations
import argparse
import collections
import hashlib
import itertools
import json
from pathlib import Path

from genesis_kernel import Universe, digest
from g016_port import token
from g019_invariants import port_class
from g025_codec import pairings
from g027_decoder import arm, qualifying, verify_history

HERE = Path(__file__).resolve().parent
SYMS=('gamma','delta')
HELPERS=('gamma','delta','epsilon')
SHAPES=tuple(pairings(8))


def retained():
    data=json.loads((HERE/'g027_results.json').read_text())
    return [w for cohort in data['cohorts'] for w in cohort['witnesses']]


def first_states(candidate):
    stages={s:arm(candidate,s,history=True) for s in SYMS}
    assert qualifying(stages['gamma'],stages['delta'])
    for stage in stages.values():verify_history(stage)
    return stages


def common_gate_records(candidate,stages):
    orig=Universe.from_state(candidate['initial_state'])
    a,b=(Universe.from_state(stages[s]['final_state']) for s in SYMS)
    r=candidate['roles']['receiver']
    records=[]
    for gate in sorted(a.agents.keys() & b.agents.keys()):
        if gate==r:continue
        if a.agents[gate]!=b.agents[gate]:continue
        if (gate,0) in a.wires or (gate,0) in b.wires:continue
        initially_present=gate in orig.agents
        initially_free=initially_present and (gate,0) not in orig.wires
        records.append({'gate':gate, 'symbol':a.agents[gate],
                        'persistent_original_node':initially_present,
                        'newly_free':not initially_free,
                        'already_free_before_first':initially_free,
                        'postbranch_same_numeric_id_only':not initially_present})
    return records


def second_trial(state,receiver,gate,symbol,helper,neutral,shape,
                 *,contact=True,trace=False):
    """Packet prepared quiescent. Host joins its principal to fixed gate ONLY.

    This function never chooses a receiver-relative destination at runtime.
    """
    u=Universe.from_state(state)
    if (gate,0) in u.wires or gate not in u.agents:raise ValueError('Gate not free')
    prior=token(u,(receiver,1))
    initial=u.state() if trace else None
    packet=u.new_agent(symbol);h=u.new_agent(helper);n=u.new_agent(neutral)
    ports=((packet,1),(packet,2),(h,0),(h,1),(h,2),(n,0),(n,1),(n,2))
    try:
        for i,j in shape:
            if not u._valid_port(ports[i]) or not u._valid_port(ports[j]):return None
            u.connect(ports[i],ports[j])
        if u.active_pairs():return None
    except (AssertionError,ValueError):return None
    prepared=u.state() if trace else None
    if contact:u.connect((packet,0),(gate,0))
    attached=u.state() if trace else None
    assert token(u,(receiver,1))==prior, 'Host changed readout directly'
    rules=[];events=[]
    try:
        for _ in range(48):
            pairs=u.active_pairs()
            if not pairs:break
            pair=pairs[0]; rule=u.rewrite(*pair)
            rules.append(rule)
            if trace:
                events.append({'pair':list(pair),'rule':rule,
                               'hash':digest(u.state()),
                               'receiver_token':token(u,(receiver,1))})
        else:return None
    except (RuntimeError,AssertionError,ValueError):return None
    new=token(u,(receiver,1))
    out={'changed':new!=prior,'after':new,
         'mutable':receiver in u.agents and port_class(u,receiver,1)=='mutable_auxiliary',
         'receiver_survives':receiver in u.agents,'native_rewrites':len(rules)}
    if trace:
        out.update({'initial_state':initial,'initial_hash':digest(initial),
                    'prepared_state':prepared,'prepared_hash':digest(prepared),
                    'attached_state':attached,'attached_hash':digest(attached),
                    'final_state':u.state(),'final_hash':digest(u.state()),
                    'events':events,'rules':rules,'packet_id':packet,'gate_id':gate,
                    'receiver_id':receiver,'input_symbol':symbol,
                    'helper':helper,'neutral':neutral,'shape':shape,'contact':contact,
                    'before':prior})
    return out


def replay_second(out):
    u=Universe.from_state(out['initial_state'])
    assert digest(u.state())==out['initial_hash']
    packet=u.new_agent(out['input_symbol'])
    h=u.new_agent(out['helper']);n=u.new_agent(out['neutral'])
    assert packet==out['packet_id']
    ports=((packet,1),(packet,2),(h,0),(h,1),(h,2),(n,0),(n,1),(n,2))
    for i,j in out['shape']:u.connect(ports[i],ports[j])
    assert digest(u.state())==out['prepared_hash']
    if out['contact']:u.connect((packet,0),(out['gate_id'],0))
    assert digest(u.state())==out['attached_hash']
    assert token(u,(out['receiver_id'],1))==out['before']
    for e in out['events']:
        assert u.rewrite(*e['pair'])==e['rule']
        assert digest(u.state())==e['hash']
        assert token(u,(out['receiver_id'],1))==e['receiver_token']
    assert digest(u.state())==out['final_hash']
    assert u.state()==out['final_state']
    assert token(u,(out['receiver_id'],1))==out['after']
    return len(out['events'])


def screen_gate(candidate,stages,gate):
    r=candidate['roles']['receiver']
    states={s:stages[s]['final_state'] for s in SYMS}
    counts=collections.Counter();example=None
    for h,n in itertools.product(HELPERS,repeat=2):
        for shape in SHAPES:
            counts['packet_designs']+=1
            arms={a+b:second_trial(states[a],r,gate,b,h,n,shape)
                  for a,b in itertools.product(SYMS,repeat=2)}
            if any(x is None for x in arms.values()):continue
            counts['four_arm_valid']+=1
            if all(x['changed'] for x in arms.values()):counts['four_arm_changed']+=1
            if all(x['mutable'] for x in arms.values()):counts['four_arm_mutable']+=1
            if all(x['changed'] and x['mutable'] for x in arms.values()):
                counts['four_arm_changed_mutable']+=1
                if all(arms[a+'gamma']['after']!=arms[a+'delta']['after'] for a in SYMS):
                    counts['four_arm_decoded_and_mutable']+=1
                    if example is None:example={'helper':h,'neutral':n,'shape':shape}
    return {'counts':dict(counts),'qualifying_example':example}


def screen_all():
    report=[];tot=collections.Counter()
    for index,candidate in enumerate(retained()):
        stages=first_states(candidate)
        gates=common_gate_records(candidate,stages)
        results=[]
        for item in gates:
            ans=screen_gate(candidate,stages,item['gate'])
            results.append({**item,**ans})
            prefix='persist_' if item['persistent_original_node'] else 'numeric_only_'
            for name,count in ans['counts'].items():tot[prefix+name]+=count
            tot['gate_candidates']+=1
            tot['persistent_gates']+=int(item['persistent_original_node'])
            tot['newly_free_persistent_gates']+=int(item['newly_free'] and item['persistent_original_node'])
        report.append({'witness_index':index,'cohort_seed':candidate['cohort_seed'],
                       'attempt_index':candidate['attempt_index'],
                       'initial_hash':digest(candidate['initial_state']),
                       'gates':results})
    return {'experiment':'G-028','protocol':'six retained G-027 native decoders; all fixed persistent common principal gates; all 6,876 partial-matching 3-agent packets per gate',
            'bounded_fixed_second_gate_handoff_found':bool(tot.get('persist_four_arm_decoded_and_mutable',0)),
            'newly_exposed_persistent_gate_found':bool(tot.get('newly_free_persistent_gates',0)),
            'single_spatial_dock_tested':False,
            'witnesses':report,'totals':dict(tot),
            'caution':'Newly generated agents with coincident numeric IDs across independent input arms are not treated as the same physical gate. All persistent gates were already free before the first input. Fixed second dock only; first-stage contact remains the G-027 gate.'}


def exhibit():
    """Two causal counterexamples: a fixed second gate that is inert, and one that locks."""
    c=json.loads((HERE/'g027_results.json').read_text())['selected']
    stages=first_states(c);r=c['roles']['receiver']
    examples={}
    for gate,shape in ((8,((0,1),)),(10,((0,1),))):
        # For gamma/delta inputs: the same packet wiring in every arm.
        outcomes={}
        for a,b in itertools.product(SYMS,repeat=2):
            state=stages[a]['final_state']
            out=second_trial(state,r,gate,b,'gamma','gamma',shape,trace=True)
            assert out is not None
            assert replay_second(out)==out['native_rewrites']
            outcomes[a[0]+b[0]]=out
        controls={a:second_trial(stages[a]['final_state'],r,gate,'gamma','gamma','gamma',shape,
                                 contact=False,trace=True) for a in SYMS}
        for out in controls.values():
            assert out is not None and out['native_rewrites']==0
            replay_second(out)
        examples[str(gate)]={'outcomes':outcomes,'no_second_contact':controls}
    return {'selected_cohort_seed':c['cohort_seed'],'selected_attempt_index':c['attempt_index'],
            'first_stage':stages,'cases':examples,
            'scope':'Preexisting free common gates; not regenerated fixed input interface'}


def verify_exhibit(x):
    c=json.loads((HERE/'g027_results.json').read_text())['selected']
    assert json.loads(json.dumps(x))==json.loads(json.dumps(exhibit()))
    count=0
    for stage in x['first_stage'].values():count+=verify_history(stage)
    for gate in x['cases'].values():
        for row in list(gate['outcomes'].values())+list(gate['no_second_contact'].values()):count+=replay_second(row)
    return count


def main():
    ap=argparse.ArgumentParser();ap.add_argument('command',choices=('run','verify','verify-archive'))
    args=ap.parse_args();path=HERE/'g028_results.json'
    if args.command=='run':
        j={'screen':screen_all(),'exhibit':exhibit()}
        path.write_text(json.dumps(j,indent=2,sort_keys=True)+'\n',encoding='utf8')
        print(json.dumps({'status':'run','witnesses':len(j['screen']['witnesses']),
                          'totals':j['screen']['totals'],'archived_rewrites':verify_exhibit(j['exhibit'])},sort_keys=True))
    else:
        j=json.loads(path.read_text())
        assert j['exhibit']==json.loads(json.dumps(exhibit()))
        count=verify_exhibit(j['exhibit'])
        if args.command=='verify':assert j['screen']==screen_all()
        assert j['screen']['totals'].get('persist_four_arm_decoded_and_mutable',0)==0
        print(json.dumps({'verified':True,'full_screen':args.command=='verify',
                          'replayed_native_rewrites':count,
                          'attempts':sum(v for k,v in j['screen']['totals'].items() if k.endswith('_packet_designs'))},sort_keys=True))

if __name__=='__main__':main()
