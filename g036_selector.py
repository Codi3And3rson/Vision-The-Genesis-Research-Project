"""G-036: two native mutually exclusive successor gates, conditioned on binary input.

Genesis's six kernel laws are NOT changed. Packet preparation, first contact,
initial topology and all counterfactual cuts are explicit host manipulations.
Native reactions are ONLY Universe.rewrite. Selector is prebuilt, finite and
not self-renewing. Release is a *port* state, not evidence of second decoding.
"""
from __future__ import annotations
import argparse
import hashlib
import itertools
import json
import random
from collections import Counter
from pathlib import Path
from genesis_kernel import Universe, digest
from g016_port import token
from g019_invariants import port_class
from g030_coupling import sever
from g033_factoring import checkpoint
from g034_mediation import original_states
from g035_active_carrier import carrier_at_checkpoint
from g022_packets import inject

ROOT = Path(__file__).resolve().parent
SYMBOLS = ('gamma','delta')
KERNEL_SHA = '67ae1afcbac32ca8d6422c95c331dfda5bba367cda8d6d4cfd2b85b9cec1ace2'
DOCK = (0,0)


def original_roles():
    return dict(receiver=1, payload=10, head=12, input_carrier=13,
                cap_b=15, primary=16)


def build(*, binding=(15,1), selector_symbol='gamma', outgoing=1,
          alternate_symbol='delta', root=None):
    """Attach two initially protected targets, preserving a dormant initial world."""
    u = Universe.from_state(root or original_states()['g033_mutable_witness'])
    r = original_roles()
    if u.active_pairs(): raise ValueError('Root unexpectedly active')
    selector = u.new_agent(selector_symbol)
    alternate = u.new_agent(alternate_symbol)
    u.connect((selector,0),tuple(binding))
    u.connect((selector,outgoing),(alternate,0))
    r.update(selector=selector,alternate=alternate)
    u.validate()
    if u.active_pairs(): raise ValueError('Selector already active')
    if (r['primary'],0) not in u.wires or (r['alternate'],0) not in u.wires:
        raise AssertionError('Both successors must initially be protected')
    return u,r


def relabel(u,roles,seed):
    rng = random.Random(seed)
    keys=sorted(u.agents);permuted=keys[:];rng.shuffle(permuted)
    mp=dict(zip(keys,permuted))
    z=Universe(capacity=u.capacity,fuel=u.fuel,next_id=u.next_id,tick=u.tick)
    z.agents={mp[n]:sym for n,sym in u.agents.items()}
    for p,q in u.wires.items():
        if p<q:z.connect((mp[p[0]],p[1]),(mp[q[0]],q[1]))
    z.validate()
    return z,{key:mp[n] for key,n in roles.items()}


def available(u,roles):
    # Both proposed gates share the *same static experimental spatial dock*.
    return [key for key in ('primary','alternate') if roles[key] in u.agents
            and (roles[key],0) not in u.wires]


def status(u,roles):
    out={}
    for key in ('primary','alternate'):
        n=roles[key]
        out[key]='consumed' if n not in u.agents else 'free' if (n,0) not in u.wires else 'protected'
    return out


def drain(u, *, scheduler='min',seed=0,trace=False,horizon=100,roles=None):
    rng=random.Random(seed);events=[]
    for i in range(horizon):
        pairs=u.active_pairs()
        if not pairs:break
        pair=pairs[0] if scheduler=='min' else pairs[-1] if scheduler=='max' else rng.choice(pairs)
        rule=u.rewrite(*pair)
        if trace:
            events.append({'kind':'native_rewrite','pair':list(pair),'rule':rule,
                           'hash':digest(u.state()),
                           **({'gate_status':status(u,roles)} if roles else {})})
    else:raise RuntimeError('Native horizon reached')
    return events


def first(symbol, *, scheduler='min',seed=0,relabel_seed=None,trace=False,design=None,intervention=None):
    if symbol not in SYMBOLS:raise ValueError('Invalid first input')
    u,roles=build(**(design or {}))
    if relabel_seed is not None:u,roles=relabel(u,roles,relabel_seed)
    initial=u.state()
    if available(u,roles):raise AssertionError('Premature dock release')
    u.agents[roles['payload']]=symbol
    u.validate()
    prepared=u.state()
    # Host packet contact: external, not native rewriting.
    u.connect((roles['input_carrier'],0),(roles['head'],0))
    contacted=u.state()
    if intervention:
        # This is a pre-contact experimental cut, which must be disclosed.
        if intervention=='cut_selector_bridge':
            sever(u,(roles['cap_b'],1))
        else:raise ValueError('Unsupported intervention')
    history=drain(u,scheduler=scheduler,seed=seed,trace=trace,roles=roles)
    r=roles['receiver']
    result={'input':symbol,'roles':roles,'status':status(u,roles),
            'available_dock':available(u,roles),'receiver_survives':r in u.agents,
            'receiver_readout':token(u,(r,2)) if r in u.agents else None,
            'receiver_mutable':r in u.agents and port_class(u,r,2)=='mutable_auxiliary',
            'native_rewrites':u.tick-contacted['tick'],
            'quiescent':not u.active_pairs(),'initial_hash':digest(initial),
            'contact_hash':digest(contacted),'final_hash':digest(u.state()),
            'host_intervention':intervention,
            'first_input_prepared_externally':True,'contact_externally':True}
    if trace:result.update(initial_state=initial,prepared_state=prepared,contacted_state=contacted,
                            final_state=u.state(),events=history)
    return result


def checkpoint_arm(symbol,mode='none', *,trace=False):
    """Intervene *after* receiver output changes, before downstream rewrites."""
    root,roles=build()
    cp=checkpoint(symbol,initial_override=root.state())
    if cp is None:raise AssertionError('No post-decoding checkpoint')
    u=Universe.from_state(cp['state']);sig=carrier_at_checkpoint(cp)
    if sig is None:raise AssertionError('No active gate carrier at checkpoint')
    action={'kind':'host_intervention','mode':mode,'changed':False,'target':None}
    port={'cut_carrier':(sig['carrier_node'],0),
          'cut_output':(cp['roles']['receiver'],2),
          'cut_selector_bridge':(roles['cap_b'],1),
          'cut_alternate_link':(roles['selector'],1)}.get(mode)
    if mode=='none':pass
    elif port is not None:
        peer=sever(u,port)
        action.update(changed=peer is not None,target=list(port),
                      peer=list(peer) if peer else None)
    elif mode=='swap_carrier_aux':
        n=sig['carrier_node']
        p1=u.wires.get((n,1));p2=u.wires.get((n,2))
        if p1:sever(u,(n,1))
        if p2:sever(u,(n,2))
        if p1:u.connect((n,2),p1)
        if p2:u.connect((n,1),p2)
        action.update(changed=bool(p1 or p2),target=[n],
                      previous_neighbors=[list(p1) if p1 else None,list(p2) if p2 else None])
    elif mode=='flip_carrier':
        n=sig['carrier_node'];old=u.agents[n]
        u.agents[n]=SYMBOLS[1-SYMBOLS.index(old)]
        u.validate();action.update(changed=True,target=[n],old_symbol=old,new_symbol=u.agents[n])
    else:raise ValueError(mode)
    action['hash']=digest(u.state())
    events=drain(u,trace=trace,roles=roles)
    r=roles['receiver']
    result={'input':symbol,'mode':mode,'roles':roles,'checkpoint':cp if trace else None,
            'active_carrier':sig,'action':action,'status':status(u,roles),
            'available_dock':available(u,roles),'receiver_readout':token(u,(r,2)) if r in u.agents else None,
            'receiver_survives':r in u.agents,
            'receiver_mutable':r in u.agents and port_class(u,r,2)=='mutable_auxiliary',
            'final_hash':digest(u.state()),'quiescent':not u.active_pairs()}
    if trace:result.update(events=events,final_state=u.state())
    return result


def second_input(first_symbol,second_symbol, *,trace=False):
    """Same spatial dock; inject exactly at the sole free gate after first drain.

    A packet is CREATED AND CONTACTED BY THE HOST. This is a diagnostic test,
    NOT a native autonomous second-message mechanism.
    """
    base=first(first_symbol,trace=True)
    u=Universe.from_state(base['final_state']);roles=base['roles']
    free=available(u,roles)
    if len(free)!=1:raise AssertionError('Dock is not unique')
    before=token(u,(roles['receiver'],2))
    state_before=u.state()
    # Self-loop packet from G-022; no host choice of internal gate beyond dock.
    gate=roles[free[0]]
    inject(u,gate,second_symbol)
    attached=u.state()
    events=drain(u,trace=trace,roles=roles)
    after=token(u,(roles['receiver'],2))
    out={'word':first_symbol+','+second_symbol,'selected_dock':free[0],
         'before_second':before,'after_second':after,'receiver_changed_by_second':before!=after,
         'receiver_survives':roles['receiver'] in u.agents,
         'native_rewrites_for_second':u.tick-state_before['tick'],
         'quiescent':not u.active_pairs(), 'second_packet_host_created':True,
         'second_contact_host_created':True,'final_hash':digest(u.state())}
    if trace:out.update(first_history=base,presecond_state=state_before,
                        second_contacted_state=attached,final_state=u.state(),events=events)
    return out


def panel():
    """Exhaustively inspect a defined local design family; not all IC worlds."""
    original,roles=build()
    base=Universe.from_state(original_states()['g033_mutable_witness'])
    free_aux=sorted(p for n,typ in base.agents.items() if typ in SYMBOLS
                    for p in [(n,1),(n,2)] if p not in base.wires)
    counts=Counter();hits=[]
    for binding,selector_symbol,outgoing,alternate_symbol in itertools.product(
            free_aux,SYMBOLS,(1,2),SYMBOLS):
        counts['enumerated']+=1
        d={'binding':binding,'selector_symbol':selector_symbol,'outgoing':outgoing,
           'alternate_symbol':alternate_symbol}
        try:
            gamma=first('gamma',design=d);delta=first('delta',design=d)
        except (AssertionError,ValueError,RuntimeError):
            counts['invalid']+=1;continue
        counts['valid']+=1
        if gamma['receiver_mutable'] and delta['receiver_mutable'] and gamma['receiver_readout']!=delta['receiver_readout']:
            counts['distinct_mutable']+=1
        if all(len(x['available_dock'])==1 for x in (gamma,delta)):
            counts['one_available_both']+=1
        if (gamma['receiver_mutable'] and delta['receiver_mutable'] and
            gamma['receiver_readout']!=delta['receiver_readout'] and
            gamma['available_dock']!=delta['available_dock'] and
            len(gamma['available_dock'])==len(delta['available_dock'])==1):
            counts['bit_selective']+=1
            if len(hits)<10:hits.append({'design':d,'gamma':gamma['status'],'delta':delta['status']})
    return {'family':'one preattached 2-agent selector, one initial free auxiliary binding, two marker types, two outgoing ports, two alternate types',
            'initial_free_aux_count':len(free_aux),'counts':dict(counts),'example_hits':hits}


def robustness(relabel_trials=64,random_schedules=32):
    c=Counter();issues=[]
    cases=[('min',0,None),('max',0,None)]+ [('random',i,None) for i in range(random_schedules)]
    cases += [('min',0,i) for i in range(relabel_trials)]
    for scheduler,seed,label in cases:
        c['paired_conditions']+=1;branches=[]
        for sym in SYMBOLS:
            res=first(sym,scheduler=scheduler,seed=seed,relabel_seed=label)
            c['arms']+=1;branches.append(res)
        good=(branches[0]['available_dock']==['primary'] and branches[1]['available_dock']==['alternate']
              and branches[0]['receiver_readout']!=branches[1]['receiver_readout']
              and all(b['receiver_mutable'] and b['quiescent'] for b in branches))
        if good:c['paired_selective']+=1
        elif len(issues)<12:issues.append({'scheduler':scheduler,'seed':seed,'relabel':label,
                                        'gamma':branches[0],'delta':branches[1]})
    return {'counts':dict(c),'exceptions':issues,'relabels':relabel_trials,'random_schedules':random_schedules}


def report():
    u,roles=build()
    arms={sym:first(sym,trace=True) for sym in SYMBOLS}
    cuts={sym:{mode:checkpoint_arm(sym,mode,trace=True)
               for mode in ('none','cut_carrier','cut_output','cut_selector_bridge','flip_carrier','swap_carrier_aux')}
          for sym in SYMBOLS}
    twoword={a+b:second_input(a,b,trace=True) for a in SYMBOLS for b in SYMBOLS}
    p=panel();rob=robustness()
    return {'experiment':'G-036','founding_kernel_sha256':hashlib.sha256((ROOT/'genesis_kernel.py').read_bytes()).hexdigest(),
            'objective_branch_selection_met':(
                 arms['gamma']['available_dock']==['primary'] and arms['delta']['available_dock']==['alternate'] and
                 all(x['receiver_mutable'] for x in arms.values())),
            'objective_reusable_two_message_decoder_met':False,
            'initial_world':u.state(),'roles':roles,'first_arms':arms,
            'postdecode_interventions':cuts,'two_message_continuations':twoword,
            'design_panel':p,'robustness':rob,
            'limitations':[
                'Both candidate gates and the selector are externally preconstructed; no native agent production or regeneration is implied.',
                'The host prepares and contacts both packets, including the second at an idealized fixed spatial dock.',
                'The selected gate differs because native branch-specific interaction consumes different preexisting agents; no host routing based on received bit.',
                'Auxiliary receiver output remains a passive readout and is NOT the causal selector wire.',
                'Post-decoding principal-pair interventions are host actions; node identity requires topology-based checks.',
                'All four second packet contacts are possible, but they do not generate distinct new receiver responses.',
                'Finite constructed computation does not establish autonomous life, indefinite renewal, or self-maintenance.'
            ]}


def replay_trace(first_result):
    u=Universe.from_state(first_result['contacted_state'])
    events=first_result['events']
    for item in events:
        assert item['kind']=='native_rewrite'
        assert item['pair'] in [list(p) for p in u.active_pairs()]
        rule=u.rewrite(*item['pair'])
        assert rule==item['rule'] and digest(u.state())==item['hash']
    assert u.state()==first_result['final_state']
    return len(events)


def replay_checkpoint(arm):
    cp=arm['checkpoint'];u=Universe.from_state(cp['initial_state'])
    roles=arm['roles'];assert digest(cp['initial_state'])==cp['initial_hash']
    u.agents[cp['roles']['payload']]=cp['symbol']
    u.connect((cp['roles']['carrier'],0),(cp['roles']['head'],0))
    assert u.state()==cp['attached_state']
    for event in cp['pre_events']:
        assert u.rewrite(*event['pair'])==event['rule']
        assert digest(u.state())==event['hash']
    assert u.state()==cp['state']
    sig=carrier_at_checkpoint(cp)
    action=arm['action'];mode=arm['mode']
    if mode in ('cut_carrier','cut_output','cut_selector_bridge'):
        port=tuple(action['target']);assert sever(u,port)==tuple(action['peer'])
    elif mode=='swap_carrier_aux':
        n=action['target'][0];p1,p2=action['previous_neighbors']
        if p1:sever(u,(n,1))
        if p2:sever(u,(n,2))
        if p1:u.connect((n,2),tuple(p1))
        if p2:u.connect((n,1),tuple(p2))
    elif mode=='flip_carrier':
        n=action['target'][0]
        assert u.agents[n]==action['old_symbol']
        u.agents[n]=action['new_symbol'];u.validate()
    else:assert mode=='none'
    assert digest(u.state())==action['hash']
    for ev in arm['events']:
        assert u.rewrite(*ev['pair'])==ev['rule']
        assert digest(u.state())==ev['hash']
    assert u.state()==arm['final_state']
    return len(cp['pre_events'])+len(arm['events'])


def verify(path,full=False):
    archived=json.loads(Path(path).read_text())
    assert archived['founding_kernel_sha256']==KERNEL_SHA
    assert archived['objective_branch_selection_met']
    result={'first_replays':0,'checkpoint_replays':0,'two_message_replays':0,'native_rewrites':0}
    for sym,arm in archived['first_arms'].items():
        result['first_replays']+=1;result['native_rewrites']+=replay_trace(arm)
    for sym,by_mode in archived['postdecode_interventions'].items():
        for mode,arm in by_mode.items():
            result['checkpoint_replays']+=1;result['native_rewrites']+=replay_checkpoint(arm)
    for word,arm in archived['two_message_continuations'].items():
        firstarm=arm['first_history']; result['native_rewrites']+=replay_trace(firstarm)
        u=Universe.from_state(arm['presecond_state']);gate=firstarm['roles'][arm['selected_dock']]
        x,y=word.split(',') if ',' in word else (word[:len(word)//2],word[len(word)//2:])
        # Archive keys explicitly name both input symbols to avoid ambiguous concatenation.
        inject(u,gate,y);assert u.state()==arm['second_contacted_state']
        for e in arm['events']:
            assert u.rewrite(*e['pair'])==e['rule']
            assert digest(u.state())==e['hash']
            result['native_rewrites']+=1
        assert u.state()==arm['final_state'];result['two_message_replays']+=1
    if full:
        assert json.loads(json.dumps(report()))==archived,'Independent G-036 numerical recomputation mismatch'
        result['all_recomputed']=True
    return result


def main():
    p=argparse.ArgumentParser();p.add_argument('command',choices=('generate','verify'))
    p.add_argument('--report',default='g036_results.json');p.add_argument('--full',action='store_true')
    a=p.parse_args();path=Path(a.report)
    if a.command=='generate':
        x=report();path.write_text(json.dumps(x,indent=2,sort_keys=True)+'\n')
        print(json.dumps({'first':{s:a['available_dock'] for s,a in x['first_arms'].items()},
                          'panel':x['design_panel']['counts'],'robustness':x['robustness']['counts']},indent=2))
    else:print(json.dumps(verify(path,a.full),indent=2))
if __name__=='__main__':main()
