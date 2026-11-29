"""G-041: a conditional native-born gate bank; host-routed, not autonomous.

This experiment preserves the six rules in genesis_kernel.Universe.rewrite.
The seed has FIVE agents, one initially free gamma entry principal, and no
prebuilt later input gates or receiver lanes. Each external input is the fixed
three-agent G-040 packet. After native computation, the experimenter locates
free DELTA principals on agents CREATED BY PRIOR NATIVE REWRITES, in the
connected component of a surviving receiver, and contacts the lowest-ID one.

Crucial limitation: inspecting the graph to choose the docking gate is HOST
routing and therefore NOT a fixed physical interface or endogenous sensing.
The root observation records only the first input; it is not a retained log.
"""
from __future__ import annotations
import argparse
import itertools
import json
import random
from collections import Counter
from pathlib import Path

from genesis_kernel import Universe, digest
from g016_port import token
from g040_cascade import SYMS, external_packet, build as g040_build

ROOT = Path(__file__).resolve().parent
KERNEL_SHA = '67ae1afcbac32ca8d6422c95c331dfda5bba367cda8d6d4cfd2b85b9cec1ace2'

def seed(*, capacity=4096, fuel=4096):
    """Five-agent host-assembled seed, with no later gate preconstructed."""
    u=Universe(capacity=capacity,fuel=fuel)
    gate=u.new_agent('gamma')
    clock=u.new_agent('delta')
    anchor=u.new_agent('delta')
    root=u.new_agent('delta')
    stopper=u.new_agent('gamma')
    u.connect((gate,1),(anchor,0))
    u.connect((anchor,1),(root,1))
    u.connect((anchor,2),(stopper,0))
    u.connect((gate,2),(clock,0))
    u.validate()
    assert len(u.agents)==5 and not u.active_pairs() and (gate,0) not in u.wires
    return u,{'initial_gate':gate,'root':root,'clock':clock,
              'anchor':anchor,'stopper':stopper}

def connected_component(u,root):
    seen={root}
    frontier=[root]
    while frontier:
        n=frontier.pop()
        for port in range(3):
            p=u.wires.get((n,port))
            if p and p[0] not in seen:
                seen.add(p[0]);frontier.append(p[0])
    return seen

def bank(u,root,native_born):
    connected=connected_component(u,root)
    return sorted(n for n in native_born
                  if n in connected and u.agents.get(n)=='delta'
                  and (n,0) not in u.wires)

def native_drain(u,*,scheduler='min',seed_value=0,horizon=120,trace=False):
    if scheduler not in ('min','max','random'):
        raise ValueError(scheduler)
    rng=random.Random(seed_value)
    events=[];total=0
    for i in range(horizon):
        pairs=u.active_pairs()
        if not pairs:break
        pair=pairs[0] if scheduler=='min' else pairs[-1] if scheduler=='max' else rng.choice(pairs)
        rule=u.rewrite(*pair)
        total+=1
        if trace:events.append({'pair':list(pair),'rule':rule,'after_hash':digest(u.state())})
    else:raise RuntimeError('Bounded rewrite horizon exhausted')
    assert not u.active_pairs()
    return total,events

def run(word,*,trace=False,scheduler='min',sched_seed=0,capacity=4096,fuel=4096):
    """Returns accepted prefix on exhaustion, never silently drops a bit."""
    word=tuple(word)
    if any(bit not in SYMS for bit in word):raise ValueError('Only gamma/delta bits')
    if len(word)<1:raise ValueError('At least one input is required')
    u,r=seed(capacity=capacity,fuel=fuel)
    initial=u.state() if trace else None
    native_born=set()
    next_gate=r['initial_gate']
    panels=[]
    first_readout=None
    for stage,bit in enumerate(word,1):
        if next_gate is None:
            break
        assert not u.active_pairs(), ('Unresolved activity before contact',stage)
        before=token(u,(r['root'],1))
        pool_before=bank(u,r['root'],native_born)
        if stage==1:
            assert next_gate==r['initial_gate']
        else:
            assert next_gate in pool_before and next_gate in native_born
            assert next_gate != r['initial_gate']
        assert (next_gate,0) not in u.wires
        gate_contacted=next_gate
        ids=external_packet(u,gate_contacted,bit)
        cutoff=u.next_id  # all later allocated IDs are from native rewrites
        contacted=u.state() if trace else None
        assert token(u,(r['root'],1))==before
        count,ev=native_drain(u,scheduler=scheduler,
                              seed_value=sched_seed+stage*100003,trace=trace)
        new_ids=set(range(cutoff,u.next_id))
        native_born.update(new_ids)
        assert count>0
        assert r['root'] in u.agents
        after=token(u,(r['root'],1))
        if stage==1:
            assert after!=before,'First contact should natively change anchored output'
            first_readout=after
        else:
            assert after==first_readout,'Fixed root observation must not be rewritten'
        new_pool=bank(u,r['root'],native_born)
        new_gate=new_pool[0] if new_pool else None
        expected_pool=(len(pool_before) if stage>1 else 1) + (1 if bit=='gamma' else -1)
        # The first interaction starts from a gamma entry, not the delta bank:
        # native first step deposits 2 on gamma, 1 on delta.
        if stage==1:expected_pool=2 if bit=='gamma' else 1
        assert len(new_pool)==expected_pool,(stage,bit,len(new_pool),expected_pool)
        panel={'stage':stage,'symbol':bit,'gate_id':gate_contacted,
               'gate_provenance':'prebuilt_first_gate' if stage==1 else 'native_created_in_prior_stage',
               'packet_ids':ids,'host_packet_manufactured':True,'host_gate_selected_by_graph_inspection':stage>1,
               'host_physical_contact':True,
               'native_rewrites':count,'native_new_agent_ids':sorted(new_ids),
               'pool_before':len(pool_before),'pool_after':len(new_pool),
               'pool_ids_after':new_pool,'next_gate_id':new_gate,
               'root_readout_before':before,'root_readout_after':after,
               'root_readout_unchanged_during_contact':True,
               'live_agents':len(u.agents),'fuel_remaining':u.fuel,
               'native_final_hash':digest(u.state()),
               'native_trace_len':len(ev) if trace else None}
        if trace:
            panel['contacted_state']=contacted
            panel['native_events']=ev
            panel['native_final_state']=u.state()
        panels.append(panel)
        next_gate=new_gate
    accepted=len(panels)
    return {'requested_word':''.join('G' if b=='gamma' else 'D' for b in word),
            'accepted_prefix_length':accepted,'accepted_word':''.join('G' if b['symbol']=='gamma' else 'D' for b in panels),
            'complete':accepted==len(word), 'stalled':accepted<len(word),
            'stalled_before_stage':accepted+1 if accepted<len(word) else None,
            'gate_available_after_final':next_gate is not None,
            'pool_after_final':panels[-1]['pool_after'] if panels else 0,
            'total_native_rewrites':sum(s['native_rewrites'] for s in panels),
            'initial_agents':5,'terminal_agents':len(u.agents),
            'root_observation':token(u,(r['root'],1)),
            'all_quiescent':not u.active_pairs(),
            'first_receiver_survived':r['root'] in u.agents,
            'roles':r,'stages':panels,
            'native_manufacture_of_gates':accepted>1,
            'packet_creation_and_all_gate_selection_remain_host_actions':True,
            'final_hash':digest(u.state()),
            **({'initial_state':initial,'final_state':u.state()} if trace else {})}

def enumeration(max_depth=8,*,scheduler='min'):
    totals={}
    for depth in range(1,max_depth+1):
        completed=0;renewed=0;rootcodes=set();examples_stall=[];pool_counter=Counter()
        for word in itertools.product(SYMS,repeat=depth):
            result=run(word,scheduler=scheduler)
            if result['complete']:
                completed+=1
                renewed+=result['gate_available_after_final']
                rootcodes.add(json.dumps(result['root_observation'],sort_keys=True))
                pool_counter[result['pool_after_final']]+=1
            elif len(examples_stall)<4:
                examples_stall.append(result['accepted_word'])
        totals[str(depth)]={'attempted':2**depth,'completed':completed,
                            'ending_with_next_gate':renewed,
                            'distinct_root_port_readouts':len(rootcodes),
                            'pool_histogram':{str(k):v for k,v in sorted(pool_counter.items())},
                            'stall_prefix_examples':examples_stall}
    return {'depths':totals,'max_depth':max_depth,
            'note':'Each word is a fresh execution from a FIVE-agent seed. Completion means the last packet contacted a native-born gate, NOT that another gate is still available.'}

def sham_control(prefix='GG'):
    # Recreate exactly the earlier stages, then assemble a next packet but DO NOT contact.
    r=run(('gamma' if x=='G' else 'delta' for x in prefix),trace=True)
    assert r['complete'] and r['gate_available_after_final']
    u=Universe.from_state(r['final_state'])
    before=digest(u.state());tick=u.tick
    gate=r['stages'][-1]['next_gate_id']
    # The host builds an otherwise identical packet with no physical contact.
    msg,hg,hd=[u.new_agent(x) for x in ('gamma','gamma','delta')]
    u.connect((msg,1),(hd,0));u.connect((msg,2),(hg,0))
    assert not u.active_pairs()
    number,events=native_drain(u)
    assert number==0 and u.tick==tick
    assert (gate,0) not in u.wires
    return {'prefix':prefix,'packet_created_without_contact':True,'native_rewrites':number,
            'gate_still_available':(gate,0) not in u.wires,
            'root_readout_unchanged':token(u,(r['roles']['root'],1))==r['root_observation'],
            'host_packet_manufacture_changes_global_state_hash':digest(u.state())!=before}

def g040_costs():
    return {str(depth):{'prebuilt_agents':len(g040_build(depth)[0].agents),
                        'prebuilt_wires':len(g040_build(depth)[0].wires)//2}
            for depth in range(3,10)}

def scheduler_probe(prefixes=('GGGGGGGGGGGG','DGGGGGGGGGGG'),random_cases=12):
    cases=[('min',0),('max',0)]+[('random',s) for s in range(random_cases)]
    data=[]
    for w in prefixes:
        for sched,seed_value in cases:
            out=run(('gamma' if x=='G' else 'delta' for x in w),
                    scheduler=sched,sched_seed=seed_value)
            data.append({'word':w,'scheduler':sched,'seed':seed_value,
                         'complete':out['complete'],'pool':out['pool_after_final'],
                         'native_rewrites':out['total_native_rewrites']})
    return {'cases':data,'all_completed':all(x['complete'] for x in data),
            'conditions':len(data)}

def run_study(*,max_depth=8,unary_length=100,trace_length=40):
    unary=run(itertools.repeat('gamma',unary_length))
    assert unary['complete'] and unary['gate_available_after_final']
    trace=run(itertools.repeat('gamma',trace_length),trace=True)
    assert trace['complete']
    return {'experiment':'G-041','kernel_sha256':KERNEL_SHA,
            'finding':'conditional native-born delta gate BANK under external host discovery and contact',
            'forty_gamma_trace':trace,
            'long_gamma_summary':{k:v for k,v in unary.items() if k not in ('stages',)},
            'long_gamma_last_stage':unary['stages'][-1],
            'all_words':enumeration(max_depth=max_depth),
            'sham_control':sham_control(),
            'scheduler_probe':scheduler_probe(),
            'g040_prebuilt_costs':g040_costs(),
            'no_claim_of_fixed_dock_or_unbounded_binary_decoder':True}

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--output',default='g041_bank_results.json')
    parser.add_argument('--depth',type=int,default=8)
    parser.add_argument('--unary',type=int,default=100)
    args=parser.parse_args()
    result=run_study(max_depth=args.depth,unary_length=args.unary)
    (ROOT/args.output).write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
    print(json.dumps({'unary_messages':result['long_gamma_summary']['accepted_prefix_length'],
                      'forty_messages_native_rewrites':result['forty_gamma_trace']['total_native_rewrites'],
                      'all_words_depths':{k:v['completed'] for k,v in result['all_words']['depths'].items()},
                      'scheduler_checks':result['scheduler_probe']['conditions']},indent=2))
