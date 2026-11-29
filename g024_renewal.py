"""G-024: sequential native exposure of a single spatially accessible input port.

The original Universe.rewrite implementation and six interaction rules remain
unchanged. The environment has a fixed dock cell, rather than a gate index or
receiver-relative external graph traversal. Only nodes at the dock can meet a
new packet. A passive, type-agnostic contact policy accepts a packet only if
exactly ONE free principal port is at the dock.

For matched words, the subsequent gate is made available by a native
annihilation of a preconstructed protective pair. The architecture is finite,
preconstructed, and accepts only its preencoded sequence, not arbitrary words.
"""
from __future__ import annotations
from collections import Counter
from itertools import product
import argparse
import json
import random
from pathlib import Path

from genesis_kernel import Universe, digest
from g016_port import token
from g019_invariants import port_class
from g022_packets import build, relabel, gate_symbols

ROOT = Path(__file__).resolve().parent
DOCK = (0, 0)
OUTSIDE = (1, 0)
ALPHABET = ('gamma','delta')


def generate(stages=8,pattern='alternating',first_symbol='gamma',relabel_seed=None):
    """Build one free dock gate and N-1 protected gates.

    Each protection pair has two disconnected principal ports until the
    previous stage annihilation connects them. The pair then annihilates,
    exposing the next gate's principal. Nothing in the run-time uses the
    stage table, which exists here only to assemble the initial experiment.
    """
    world,r,pairs,terminal,gates,types=build(stages,pattern,first_symbol)
    world.capacity=max(world.capacity, 8*stages+64)
    world.fuel=max(world.fuel, 8*stages+64)
    caps=[]
    for i in range(1,stages):
        cap_a=world.new_agent('gamma')
        cap_b=world.new_agent('gamma')
        a,b=pairs[i-1]
        # Auxiliary-2 on 'a' and the unused transfer arm of 'b' are
        # exposed in the G-022 design. After stage annihilation the two
        # connected cap principals activate the next release.
        b_open=1 if world.agents[a]=='gamma' else 2
        world.connect((cap_a,1),(gates[i],0))
        world.connect((cap_a,0),(a,2))
        world.connect((cap_b,0),(b,b_open))
        caps.append((cap_a,cap_b))
    positions={n:OUTSIDE for n in world.agents}
    for g in gates:positions[g]=DOCK
    if relabel_seed is not None:
        # Structural relabel, with physical coordinates renamed consistently.
        rng=random.Random(relabel_seed)
        old=sorted(world.agents);new=old[:];rng.shuffle(new)
        ids=dict(zip(old,new))
        v=Universe(capacity=world.capacity,fuel=world.fuel,next_id=world.next_id,tick=world.tick)
        v.agents={ids[n]:sym for n,sym in world.agents.items()}
        for a,b in world.wires.items():
            if a<b:v.connect((ids[a[0]],a[1]),(ids[b[0]],b[1]))
        world=v
        r=ids[r];pairs=[(ids[a],ids[b]) for a,b in pairs]
        gates=[ids[g] for g in gates]
        caps=[(ids[a],ids[b]) for a,b in caps]
        positions={ids[n]:pos for n,pos in positions.items()}
    world.validate()
    assert not world.active_pairs(), 'The source must start quiescent'
    assert len(free_at_dock(world,positions))==1
    return world,r,positions,{'stages':stages,'pattern':pattern,'first':first_symbol,
                               'gates':gates,'caps':caps,'pairs':pairs,'types':types}


def free_at_dock(world,positions):
    """Type/ID agnostic physical encounter candidates; no stage/receiver lookup."""
    return [n for n,cell in positions.items()
            if cell==DOCK and n in world.agents and (n,0) not in world.wires]


def spatial_state(positions):
    return [[n,list(cell)] for n,cell in sorted(positions.items())]


def attach_at_dock(world,positions,symbol):
    """Host introduces a packet at the SAME fixed cell on every round.

    Exactly one exposed principal is required for deterministic collision.
    The matching stage type is never consulted by this contact policy.
    """
    if symbol not in ALPHABET:raise ValueError('gamma/delta packets only')
    choices=free_at_dock(world,positions)
    if len(choices)!=1:return None, choices
    destination=choices[0]
    packet=world.new_agent(symbol)
    positions[packet]=DOCK
    world.connect((packet,1),(packet,2))
    world.connect((packet,0),(destination,0))
    world.validate()
    return packet,choices


def native_drain(world,positions,*,scheduler='min',seed=0,horizon=100,on_rewrite=None):
    """Pure scheduling/environmental bookkeeping, not a new rewrite rule."""
    if scheduler not in ('min','max','random'):raise ValueError('bad scheduler')
    rng=random.Random(seed)
    result=[]
    for _ in range(horizon):
        pairs=world.active_pairs()
        if not pairs:return result
        a,b=(pairs[0] if scheduler=='min' else pairs[-1]
             if scheduler=='max' else rng.choice(pairs))
        prior=set(world.agents)
        # Spawned agents inherit the location of their interaction pair.
        # Matching cases are annihilations, so they never create any.
        loc=positions[a] if positions[a]==positions[b] else OUTSIDE
        rule=world.rewrite(a,b)
        after=set(world.agents)
        for n in prior-after:positions.pop(n)
        for n in after-prior:positions[n]=loc
        result.append(rule)
        if on_rewrite:on_rewrite([a,b],rule)
    raise RuntimeError('Native computation did not quiesce within horizon')


def run(word,*,stages=8,pattern='alternating',first_symbol='gamma',
        relabel_seed=None,scheduler='min',scheduler_seed=11,history=False):
    if len(word)>stages or any(x not in ALPHABET for x in word):
        raise ValueError('Invalid input sequence')
    w,r,positions,design=generate(stages,pattern,first_symbol,relabel_seed)
    initial=w.state();initial_places=spatial_state(positions)
    previous=digest({'g024':'initial','world':digest(initial),'locations':digest(initial_places)})
    events=[];rows=[];halt=None
    def record(kind,**kwargs):
        nonlocal previous
        payload={'kind':kind,**kwargs,'world_hash':digest(w.state()),
                 'locations_hash':digest(spatial_state(positions)),
                 'previous_event_hash':previous}
        payload['event_hash']=digest({'previous_event_hash':previous,
               'payload':{k:v for k,v in payload.items() if k not in ('previous_event_hash','event_hash')}})
        previous=payload['event_hash']
        if history:events.append(payload)
    for index,symbol in enumerate(word):
        assert not w.active_pairs(), 'Each round starts from a quiescent world'
        before=token(w,(r,1))
        packet,candidates=attach_at_dock(w,positions,symbol)
        if packet is None:
            halt='no_unique_spatial_contact'
            break
        gate=candidates[0]
        assert token(w,(r,1))==before,'The host contact cannot directly change readout'
        record('external_spatial_packet',round=index+1,packet=packet,gate=gate,
               symbol=symbol,position=list(DOCK),loop=True)
        rules=native_drain(w,positions,scheduler=scheduler,
                    seed=scheduler_seed+index,horizon=100,
                    on_rewrite=lambda pair,rule:record('native_rewrite',round=index+1,
                                                       pair=pair,rule=rule))
        after=token(w,(r,1))
        survives=r in w.agents
        mutable=survives and port_class(w,r,1)=='mutable_auxiliary'
        choices=free_at_dock(w,positions)
        rows.append({'round':index+1,'packet_symbol':symbol,'packet':packet,
            'contact_gate':gate,'native_rules':rules,'before':before,'after':after,
            'changed':before!=after,'receiver_survives':survives,'receiver_mutable':mutable,
            'dock_free_principal_count':len(choices),
            'world_hash':digest(w.state()),'remaining_agents':len(w.agents)})
        if not survives or not mutable:
            halt='receiver_absorbed_or_lost'
            break
    answer={'experiment':'G-024','stages':stages,'pattern':pattern,
       'first_symbol':first_symbol,'word':list(word),'processed':len(rows),
       'all_processed':len(rows)==len(word),'receiver':r,
       'receiver_survives':r in w.agents,
       'receiver_mutable':r in w.agents and port_class(w,r,1)=='mutable_auxiliary',
       'changed_rounds':sum(row['changed'] for row in rows),
       'native_rewrites':sum(len(row['native_rules']) for row in rows),
       'external_packets':len(rows),'dock_contact_cell':list(DOCK),
       'future_contact_slots':len(free_at_dock(w,positions)),
       'halt':halt,'rows':rows,
       'initial_hash':digest(initial),'final_hash':digest(w.state()),
       'final_locations_hash':digest(spatial_state(positions))}
    if history:answer.update({'initial_state':initial,
                              'initial_locations':initial_places,
                              'final_state':w.state(),
                              'final_locations':spatial_state(positions),
                              'events':events,'last_event_hash':previous})
    return answer


def search_words(length=7):
    trials=[]
    for pattern,first in product(('alternating','uniform'),ALPHABET):
        for choice in product(ALPHABET,repeat=length):
            result=run(choice,stages=length+1,pattern=pattern,first_symbol=first)
            good=(result['all_processed'] and result['changed_rounds']==length and
                  result['receiver_mutable'] and result['future_contact_slots']==1)
            trials.append({'pattern':pattern,'first':first,'word':''.join(x[0] for x in choice),
                           'processed':result['processed'],'good':good,
                           'halt':result['halt']})
    winners=[x for x in trials if x['good']]
    return {'length':length,'attempts':len(trials),'successes':len(winners),
            'successful_words':winners,'response_distribution':dict(sorted(
                 Counter(t['processed'] for t in trials).items())),
            'all_results':trials}


def scale():
    report=[]
    for n in (7,8,12,32,64,96):
        for pattern,first in product(('alternating','uniform'),ALPHABET):
            word=gate_symbols(n,pattern,first)
            a=run(word,stages=n,pattern=pattern,first_symbol=first)
            report.append({'stages':n,'pattern':pattern,'first':first,
                'completed':a['all_processed'],'responses':a['changed_rounds'],
                'rewrites':a['native_rewrites'],
                'receiver_mutable':a['receiver_mutable'],
                'future_contact_slots':a['future_contact_slots'],
                'all_intermediate_slots_unique':all(x['dock_free_principal_count']==1 for x in a['rows'][:-1]),
                'expected_rewrites':3*n-1})
    return report


def test_relabels():
    outcomes=[]
    for pattern,first in product(('alternating','uniform'),ALPHABET):
        word=gate_symbols(8,pattern,first)[:7]
        a=run(word,pattern=pattern,first_symbol=first)
        expected=[(r['native_rules'],r['after'],r['dock_free_principal_count']) for r in a['rows']]
        good=0
        for trial in range(64):
            b=run(word,pattern=pattern,first_symbol=first,relabel_seed=10000+trial)
            good+=expected==[(r['native_rules'],r['after'],r['dock_free_principal_count']) for r in b['rows']]
        outcomes.append({'pattern':pattern,'first':first,'passed':good,'total':64})
    return outcomes


def test_schedulers():
    outcomes=[]
    word=gate_symbols(12,'alternating','gamma')[:11]
    standard=run(word,stages=12)
    expected=[(r['native_rules'],r['after']) for r in standard['rows']]
    for scheduler in ('min','max','random'):
        for seed in range(16):
            b=run(word,stages=12,scheduler=scheduler,scheduler_seed=seed)
            outcomes.append({'scheduler':scheduler,'seed':seed,
                             'passed':expected==[(r['native_rules'],r['after']) for r in b['rows']]})
    return {'trials':len(outcomes),'passed':sum(x['passed'] for x in outcomes),'details':outcomes}


def ablations():
    # Remove one of the first stage's two links to the next protection pair.
    outcomes=[]
    for cut in ('cap_activation_a','cap_activation_b','cap_to_next_gate'):
        w,r,pos,construction=generate(8)
        cap_a,cap_b=construction['caps'][0]
        a,b=construction['pairs'][0]
        if cut=='cap_activation_a':edge=(cap_a,0)
        elif cut=='cap_activation_b':edge=(cap_b,0)
        else:edge=(cap_a,1)
        peer=w.wires.pop(edge);w.wires.pop(peer)
        w.validate()
        packet,choices=attach_at_dock(w,pos,'gamma')
        rules=native_drain(w,pos)
        next_gate=construction['gates'][1]
        outcomes.append({'cut':cut,'rules':rules,
                         'next_gate_exposed':next_gate in free_at_dock(w,pos),
                         'current_stage_readout_changed':token(w,(r,1))['symbol']=='delta',
                         'dock_free_ports':len(free_at_dock(w,pos))})
    return outcomes


def fixed_node_theorem():
    # This is a property of native Universe.rewrite's definition: every
    # principal-principal interaction deletes both of its original agents.
    w,r,pos,meta=generate(8)
    gate=free_at_dock(w,pos)[0]
    inp,_=attach_at_dock(w,pos,'gamma')
    active=w.active_pairs()
    assert len(active)==1 and gate in active[0] and inp in active[0]
    pair=active[0]
    w.rewrite(*pair)
    return {'first_gate':gate,'packet':inp,'rule':'gamma-gamma',
            'both_consumed':gate not in w.agents and inp not in w.agents,
            'claim':'a fixed agent principal cannot receive two native principal-principal interactions while surviving'}


def experiment():
    return {'experiment':'G-024','architecture':'native cap-pair release at a fixed spatial dock',
            'scale':scale(),'exhaustive_sequences':search_words(),
            'relabels':test_relabels(),'schedulers':test_schedulers(),
            'cuts':ablations(),'fixed_node':fixed_node_theorem(),
            'limitations':['prebuilt finite stages and caps',
             'only preencoded input words succeed',
             'packets are externally created and looped',
             'dock positions are a separate environmental hypothesis',
             'fixed spatial cell is not the same fixed surviving agent',
             'no autonomous sender or circuit regeneration']}


def archive():
    cases=[('alternating_gamma_7',gate_symbols(8,'alternating','gamma')[:7],8,'alternating','gamma'),
           ('alternating_delta_12',gate_symbols(12,'alternating','delta'),12,'alternating','delta'),
           ('uniform_gamma_8',gate_symbols(8,'uniform','gamma'),8,'uniform','gamma'),
           ('mismatched_input',['delta','gamma'],8,'alternating','gamma')]
    return {'experiment':'G-024','histories':[{'name':name,
            'result':run(word,stages=n,pattern=pattern,first_symbol=first,history=True)}
            for name,word,n,pattern,first in cases]}


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('action',choices=('experiment','archive','sample'))
    ap.add_argument('--output',default=None)
    args=ap.parse_args()
    data=experiment() if args.action=='experiment' else archive() if args.action=='archive' else run(gate_symbols(8)[:7],history=True)
    path=ROOT/(args.output or ('g024_report.json' if args.action=='experiment' else 'g024_archive.json'))
    path.write_text(json.dumps(data,indent=2,sort_keys=True)+'\n')
    print(json.dumps({'action':args.action,'output':str(path),'bytes':path.stat().st_size}))

if __name__=='__main__':main()
