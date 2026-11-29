"""G-048: Closed initial-net manufacture/delivery of native-born binary carriers.

The experimenter builds the entire finite initial graph once. Runtime invokes
ONLY Universe.rewrite (or the same rule through Universe.step), with no new_agent,
connect, packet allocation, contact, or external boundary adapter after t=0.
The binary word is PRE-ENCODED in the initial sender-side wiring. This shows
endogenous carrier birth and causal delivery, NOT spontaneous information,
self-sustaining communication, or unbounded memory.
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
from g036_selector import relabel

ROOT=Path(__file__).resolve().parent
KERNEL_SHA=hashlib.sha256((ROOT/'genesis_kernel.py').read_bytes()).hexdigest()
SYMBOLS={'G':'gamma','D':'delta'}


def initial(word: str, *, relay: bool=False, active=True, connected=True,
            capacity=None, fuel=None):
    """Initial architecture only; no mutations except rewrites after return.

    A gamma-delta sender's commutation creates four NEW agents. The side of the
    sender attached to receiver.principal selects a newly born gamma (G) or
    delta (D) as the carrier. An anchored delta register reads only receiver's
    auxiliary port; it starts IDENTICAL in both encoded versions.
    """
    if not isinstance(word,str) or not word or any(c not in SYMBOLS for c in word):
        raise ValueError('Expected a nonempty G/D word')
    n=len(word)
    capacity = capacity if capacity is not None else max(64, 12*n+16)
    fuel = fuel if fuel is not None else max(64, 4*n+16)
    u=Universe(capacity=capacity,fuel=fuel)
    roles={}
    for i,bit in enumerate(word):
        a=u.new_agent('gamma')
        b=u.new_agent('delta')
        receiver=u.new_agent('gamma')
        register=u.new_agent('delta')
        roles[f'sender_gamma_{i}']=a
        roles[f'sender_delta_{i}']=b
        roles[f'receiver_{i}']=receiver
        roles[f'register_{i}']=register
        if active:
            u.connect((a,0),(b,0))
        if connected:
            # The source creates GAMMA on the delta side, DELTA on gamma side.
            u.connect((receiver,0),((b if bit=='G' else a),1))
        u.connect((register,1),(receiver,1))
        if relay:
            downstream=u.new_agent('gamma')
            downstream_register=u.new_agent('delta')
            roles[f'downstream_{i}']=downstream
            roles[f'downstream_register_{i}']=downstream_register
            u.connect((receiver,2),(downstream,0))
            u.connect((downstream_register,1),(downstream,1))
    u.validate()
    assert len(u.agents)==n*(6 if relay else 4)
    assert len(u.active_pairs())==(n if active else 0)
    for i in range(n):
        assert token(u,(roles[f'register_{i}'],1)) == {
            'status':'linked','symbol':'gamma','peer_port':1}
    return u,roles


def observe(u,register):
    t=token(u,(register,1))
    if t=={'status':'linked','symbol':'delta','peer_port':1}:
        return 'G'
    if t=={'status':'linked','symbol':'delta','peer_port':0}:
        return 'D'
    return '?'


def forward_observe(u,register):
    t=token(u,(register,1))
    if t=={'status':'linked','symbol':'gamma','peer_port':1}:
        return 'idle'
    if t=={'status':'linked','symbol':'delta','peer_port':0}:
        return 'D'
    return '?'


def advance(u,roles,*,expected_word=None,scheduler='min',seed=0,trace=False,horizon=None):
    if scheduler not in ('min','max','random'):
        raise ValueError('Unsupported scheduler')
    rng=random.Random(seed)
    initial_next=u.next_id
    initial_arity=len(u.agents)
    initial_pairs=len(u.active_pairs())
    events=[]
    source_ids={roles[k] for k in roles if k.startswith('sender_gamma_') or k.startswith('sender_delta_')}
    receivers={v for k,v in roles.items() if k.startswith('receiver_')}
    downstream={v for k,v in roles.items() if k.startswith('downstream_') and not k.startswith('downstream_register_')}
    counts=Counter()
    delivered=[]
    if horizon is None:horizon=2*initial_pairs+(initial_pairs if downstream else 0)+16
    for _ in range(horizon):
        pairs=u.active_pairs()
        if not pairs:break
        pair=pairs[0] if scheduler=='min' else pairs[-1] if scheduler=='max' else rng.choice(pairs)
        before={v:u.agents[v] for v in pair}
        born_before=u.next_id
        target='sender' if all(v in source_ids for v in pair) else ('receiver' if any(v in receivers for v in pair) else ('downstream' if any(v in downstream for v in pair) else 'other'))
        if target=='receiver':
            assert any(v>=initial_next for v in pair), 'No native-born carrier delivered'
            receiver_id=next(v for v in pair if v in receivers)
            index=next(i for i in range(initial_pairs) if roles[f'receiver_{i}']==receiver_id)
            carrier_id=next(v for v in pair if v!=receiver_id)
            carrier_symbol=u.agents[carrier_id]
            if expected_word is not None:
                assert carrier_symbol==SYMBOLS[expected_word[index]], 'Wrong native-born symbol delivered'
            delivered.append({'index':index,'receiver_id':receiver_id,
                              'native_born_carrier_id':carrier_id,'carrier_symbol':carrier_symbol})
        if target=='downstream':
            assert any(v>=initial_next for v in pair), 'No native-born forwarding carrier'
        rule=u.rewrite(*pair)
        counts[target]+=1
        if trace:
            events.append({'pair':list(pair),'symbols_before':[before[pair[0]],before[pair[1]]],
                           'stage':target,'native_rule':rule,
                           'new_ids':list(range(born_before,u.next_id)),
                           'after_sha256':digest(u.state())})
    else:
        raise RuntimeError('Native rewrite horizon reached')
    assert not u.active_pairs()
    return {'native_rewrites':sum(counts.values()),'native_rule_count_by_stage':dict(counts),
            'born_agents':u.next_id-initial_next,'initial_agents':initial_arity,
            'terminal_agents':len(u.agents), 'initial_active_pairs':initial_pairs,
            'delivered_carriers':sorted(delivered,key=lambda d:d['index']),
            'native_events':events if trace else None}


def run(word, *,relay=False,scheduler='min',seed=0,relabel_seed=None,trace=False):
    u,roles=initial(word,relay=relay)
    if relabel_seed is not None:u,roles=relabel(u,roles,relabel_seed)
    initial_state=u.state() if trace else None
    initial_next=u.next_id
    before=[token(u,(roles[f'register_{i}'],1)) for i in range(len(word))]
    assert len(set(map(str,before)))==1
    metrics=advance(u,roles,expected_word=word,scheduler=scheduler,seed=seed,trace=trace)
    result=''.join(observe(u,roles[f'register_{i}']) for i in range(len(word)))
    assert result==word
    assert metrics['native_rule_count_by_stage'].get('sender')==len(word)
    assert metrics['native_rule_count_by_stage'].get('receiver')==len(word)
    if relay:
        forwarded=''.join('D' if forward_observe(u,roles[f'downstream_register_{i}'])=='D' else 'G' for i in range(len(word)))
        assert forwarded==word
        assert metrics['native_rule_count_by_stage'].get('downstream',0)==word.count('D')
    else:forwarded=None
    return {'experiment':'G-048 finite closed-net endogenous carrier manufacture',
            'initial_word_preencoded_by_host':word,
            'recorded_word':result,'relay':relay,'relay_observations':forwarded,
            'no_host_actions_after_initialization':True,
            'no_new_packets_or_external_contacts_during_execution':True,
            'native_born_carrier_delivered_for_every_bit':True,
            'native_forwarding_reaction_count':word.count('D') if relay else 0,
            'seed_capacity':u.capacity,'initial_fuel':u.fuel+u.tick,
            'remaining_fuel':u.fuel,'initial_next_id':initial_next,
            'roles':roles,'final_state_sha256':digest(u.state()),
            **{k:v for k,v in metrics.items() if k!='native_events'},
            **({'initial_state':initial_state,'native_events':metrics['native_events'],
                'final_state':u.state()} if trace else {})}


def exhaustive(depth=8,relay=False):
    words=set()
    by_rewrites=Counter()
    total=0
    for bits in itertools.product('GD',repeat=depth):
        word=''.join(bits);r=run(word,relay=relay)
        words.add(r['recorded_word'])
        by_rewrites[str(r['native_rewrites'])]+=1
        total+=r['native_rewrites']
    assert len(words)==2**depth
    return {'depth':depth,'histories':2**depth,'distinct_terminal_readouts':len(words),
            'relay':relay,'total_native_rewrites':total,'rewrites_distribution':dict(sorted(by_rewrites.items())),
            'host_contacts_after_init':0,'host_packet_allocations_after_init':0,
            'message_values_preprogrammed_at_init':True}


def no_source_control():
    u,roles=initial('G',active=False)
    assert not u.active_pairs()
    assert observe(u,roles['register_0'])=='?'
    return {'seed_before':u.state(),'native_rewrites':0,'readout':'?',
            'sender_principal_pair_missing':True}


def disconnected_control():
    u,roles=initial('G',connected=False)
    before=token(u,(roles['register_0'],1))
    m=advance(u,roles)
    assert m['native_rule_count_by_stage']=={'sender':1}
    assert token(u,(roles['register_0'],1))==before
    return {'native_rewrites':m['native_rewrites'],
            'sender_created_new_agents':m['born_agents']==4,
            'receiver_unchanged':True,'receiver_readout':'?'}


def fuel_control():
    u,roles=initial('D',fuel=1)
    assert u.fuel==1
    event=u.step()
    assert event and event['rule']=='gamma-delta'
    assert observe(u,roles['register_0'])=='?'
    assert u.active_pairs() and u.fuel==0
    try:u.step()
    except RuntimeError as e:
        assert 'fuel' in str(e).lower()
    else:raise AssertionError('Expected fuel exhaustion')
    return {'one_native_step_cannot_deliver':True,'fuel_exhaustion_observed':True,
            'readout':'?','native_rewrites':1}


def relabel_and_schedule():
    counts=Counter()
    for word in ('G','D','GD','DG','GGDDGGDD','DDGGDDGG'):
        baseline=run(word,relay=True)
        for i in range(12):
            r=run(word,relay=True,relabel_seed=i)
            assert r['recorded_word']==baseline['recorded_word']
            assert r['native_rewrites']==baseline['native_rewrites']
            counts['relabel_cases']+=1
        for scheduler,seed in (('max',0),('random',1),('random',87),('random',941)):
            r=run(word,relay=True,scheduler=scheduler,seed=seed)
            assert r['recorded_word']==baseline['recorded_word']
            assert r['native_rewrites']==baseline['native_rewrites']
            counts['scheduler_cases']+=1
    return dict(counts)


def study():
    witnesses={w:run(w,relay=True,trace=True) for w in ('G','D','GDGDGGDD','GGGGGGGG','DDDDDDDD','GD'*8)}
    serial_witnesses={f'{bit}:{depth}':run_serial(bit,depth,trace=True)
                      for bit,depth in (('G',8),('D',8),('G',64),('D',64))}
    return {'release':'G-048','kernel_sha256':KERNEL_SHA,
            'serial_witnesses':serial_witnesses,
            'serial_64D':run_serial('D',64),
            'serial_64G':run_serial('G',64),
            'serial_no_source':serial_no_source_control(),
            'serial_fuel_control':serial_fuel_control(),
            'witnesses':witnesses,
            'exhaustive_eight':exhaustive(),
            'exhaustive_eight_with_conditional_forwarding':exhaustive(relay=True),
            'long_closed_net':run('GD'*32,relay=True),
            'no_source_control':no_source_control(),
            'disconnected_control':disconnected_control(),
            'fuel_control':fuel_control(),
            'invariance':relabel_and_schedule(),
            'all_runtime_mutations_are_original_native_rewrites':True,
            'native_carriers_generated_after_seed':True,
            'no_postinit_host_routing':True,
            'preencoded_finite_message_information':True,
            'spontaneous_unbounded_communication_proven':False}

# The serial construction is defined below (outside the module's command-line
# entrypoint); it must be initialized in full before ANY native step executes.
def initial_serial(first_bit='D',depth=4,*,capacity=None,fuel=None,active=True):
    """One initial active pair; natively propagates D into dormant relays.

    Only the first sender is active at tick 0. Each D-induced native-birth
    carrier activates the NEXT dormant gamma relay, which manufactures another
    native-born delta for the next recipient. This is finite prewired relay
    hardware; it is not spontaneous multi-symbol invention or regeneration.
    """
    if first_bit not in SYMBOLS or not isinstance(depth,int) or depth<1:
        raise ValueError('Expected G/D and positive serial depth')
    u=Universe(capacity=capacity if capacity is not None else max(64,8*depth+16),
               fuel=fuel if fuel is not None else max(64,2*depth+16))
    roles={}
    source_g=u.new_agent('gamma');source_d=u.new_agent('delta')
    roles['source_gamma']=source_g;roles['source_delta']=source_d
    if active:u.connect((source_g,0),(source_d,0))
    previous=None
    for i in range(depth):
        if i>0:
            dormant=u.new_agent('gamma')
            roles[f'relay_{i}']=dormant
            u.connect((previous,2),(dormant,0))
        receiver=u.new_agent('gamma');reg=u.new_agent('delta')
        roles[f'receiver_{i}']=receiver;roles[f'register_{i}']=reg
        u.connect((receiver,1),(reg,1))
        if i==0:u.connect((receiver,0),((source_d if first_bit=='G' else source_g),1))
        else:u.connect((receiver,0),(dormant,1))
        previous=receiver
    assert len(u.agents)==3*depth+1
    assert u.active_pairs()==([(source_g,source_d)] if active else [])
    u.validate()
    return u,roles


def run_serial(first_bit='D',depth=4,*,trace=False,relabel_seed=None):
    u,roles=initial_serial(first_bit,depth)
    if relabel_seed is not None:u,roles=relabel(u,roles,relabel_seed)
    original_ids=set(u.agents);birth_threshold=u.next_id
    state=u.state() if trace else None
    events=[];record=[]
    while True:
        pairs=u.active_pairs()
        if not pairs:break
        assert len(pairs)==1,'Serial experiment requires exactly one active pair'
        pair=pairs[0];old_next=u.next_id
        pair_symbols=[u.agents[x] for x in pair]
        if any(x in {roles[f'receiver_{i}'] for i in range(depth)} for x in pair):
            assert any(x>=birth_threshold for x in pair),'Recipient requires native-born carrier'
        rule=u.rewrite(*pair)
        if trace:
            events.append({'pair':list(pair),'rule':rule,'symbols_before':pair_symbols,
                           'native_births':list(range(old_next,u.next_id)),
                           'after_sha256':digest(u.state())})
        record.append(rule)
        assert u.tick<=2*depth
    outputs=''.join(observe(u,roles[f'register_{i}']) for i in range(depth))
    assert outputs==(('D'*depth) if first_bit=='D' else ('G'+'?'*(depth-1)))
    assert u.tick==(2*depth if first_bit=='D' else 2)
    assert all(x in ('gamma-delta','gamma-gamma') for x in record)
    return {'first_bit_preencoded_by_host':first_bit,'depth':depth,
            'only_one_initial_active_pair':True,
            'no_host_actions_after_initialization':True,
            'observations':outputs,'native_rewrites':u.tick,
            'native_births':u.next_id-birth_threshold,
            'initial_agents':len(original_ids),
            'final_agents':len(u.agents),'initial_capacity':u.capacity,
            'initial_fuel':u.fuel+u.tick,'remaining_fuel':u.fuel,
            'roles':roles,'final_state_sha256':digest(u.state()),
            **({'initial_state':state,'events':events,'final_state':u.state()} if trace else {})}


def serial_no_source_control(depth=8):
    u,roles=initial_serial('D',depth,active=False)
    assert u.tick==0 and not u.active_pairs()
    assert ''.join(observe(u,roles[f'register_{i}']) for i in range(depth))=='?'*depth
    return {'depth':depth,'no_active_pairs':True,'native_rewrites':0,
            'observations':'?'*depth,'no_host_reactivation':True}


def serial_fuel_control(depth=8):
    u,roles=initial_serial('D',depth,fuel=1)
    assert len(u.active_pairs())==1
    assert u.step()['rule']=='gamma-delta'
    assert u.fuel==0 and u.active_pairs()
    assert ''.join(observe(u,roles[f'register_{i}']) for i in range(depth))=='?'*depth
    try:u.step()
    except RuntimeError as exc:assert 'fuel' in str(exc).lower()
    else:raise AssertionError('Fuel budget was not enforced')
    return {'depth':depth,'native_rewrites':1,'failed_on_fuel_exhaustion':True,
            'observations':'?'*depth}


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--save',action='store_true')
    args=p.parse_args()
    result=study()
    if args.save:
        (ROOT/'g048_endogenous_results.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
    summary={k:v for k,v in result.items() if k not in ('witnesses','serial_witnesses')}
    print(json.dumps(summary,indent=2))
