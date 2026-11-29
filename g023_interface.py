"""G-023 — receiver-relative packet routing, not a fixed physical socket.

The experimental controller follows two native wires from the same surviving
receiver (receiver aux1 -> stage agent aux1 -> gate aux1) to find the currently
exposed gate's principal. It NEVER consults stage indices, gate tables or
agent numerical ordering. The controller itself performs each external packet
attachment; this is NOT autonomous packet routing or a single physical socket.
Native transformations are exclusively Universe.rewrite from Genesis Seed 0.1.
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
from g022_packets import build, inject, drain, relabel, gate_symbols

ROOT=Path(__file__).resolve().parent
ALPHABET=('gamma','delta')


def resolve_socket(world:Universe, receiver:int):
    """Uniform *external* two-edge lookup. Returns (gate_id, gate_symbol), or None.

    The receiver is a fixed *anchor*, not a fixed wire socket. This method is
    deliberately forbidden from receiving any stage number or gate table.
    """
    if receiver not in world.agents: return None
    peer=world.wires.get((receiver,1))
    if peer is None or peer[1]!=1: return None
    a=peer[0]
    if a not in world.agents: return None
    gate_aux=world.wires.get((a,0))
    if gate_aux is None or gate_aux[1]!=1: return None
    gate=gate_aux[0]
    if gate not in world.agents or world.agents[gate] not in ALPHABET: return None
    if (gate,0) in world.wires: return None
    return gate,world.agents[gate]


def run(word,*,stages=8,pattern='alternating',first_symbol='gamma',
        relabel_seed=None,scheduler='min',scheduler_seed=31,history=False):
    """Keep one world alive while sending an externally chosen binary word."""
    if not word or any(x not in ALPHABET for x in word) or len(word)>stages:
        raise ValueError('word must contain 1..stages gamma/delta symbols')
    w,r,p,terminal,gates,types=build(stages,pattern,first_symbol)
    if relabel_seed is not None:
        w,r,p,terminal,gates=relabel(w,r,p,terminal,gates,relabel_seed)
    initial=w.state();rows=[];events=[]
    previous=digest({'g023':'initial','state_hash':digest(initial)})
    def event(kind,**kwargs):
        nonlocal previous
        payload={'kind':kind,**kwargs,'state_hash':digest(w.state()),'previous_event_hash':previous}
        payload['event_hash']=digest({'previous_event_hash':previous,
              'payload':{k:v for k,v in payload.items() if k not in ('previous_event_hash','event_hash')}})
        previous=payload['event_hash']
        if history: events.append(payload)
    stopped=None
    for index,symbol in enumerate(word):
        assert not w.active_pairs(), 'new inputs must enter at quiescent checkpoints'
        socket=resolve_socket(w,r)
        if socket is None:
            stopped='no_receiver_relative_socket'
            break
        gate,gate_symbol=socket
        before=token(w,(r,1))
        packet=inject(w,gate,symbol,loop=True)
        assert token(w,(r,1))==before
        event('external_packet',round=index+1,symbol=symbol,gate=gate,packet=packet,loop=True)
        rules=drain(w,horizon=96,scheduler=scheduler,scheduler_seed=scheduler_seed+index,
                    on_rewrite=lambda pair,rule:event('native_rewrite',round=index+1,pair=pair,rule=rule))
        after=token(w,(r,1));survives=r in w.agents
        mutable=survives and port_class(w,r,1)=='mutable_auxiliary'
        rows.append({'round':index+1,'symbol':symbol,'gate_symbol':gate_symbol,
            'matched':symbol==gate_symbol,'gate':gate,'packet':packet,
            'rules':rules,'before':before,'after':after,
            'changed':before!=after,'receiver_survives':survives,
            'receiver_mutable':mutable,'state_hash':digest(w.state())})
        if not survives or not mutable:
            stopped='receiver_absorbed_or_lost'
            break
    outcome={'stages':stages,'pattern':pattern,'first_symbol':first_symbol,
             'word':list(word),'processed':len(rows),'all_processed':len(rows)==len(word),
             'successful_responses':sum(x['changed'] and x['receiver_survives'] and x['receiver_mutable'] for x in rows),
             'seven_continuous':len(rows)>=7 and all(x['changed'] and x['receiver_mutable'] for x in rows[:7]),
             'future_socket':resolve_socket(w,r) is not None,
             'same_receiver':r in w.agents,'stopped':stopped,
             'rewrites':sum(len(x['rules']) for x in rows),'external_packets':len(rows),
             'receiver':r,'initial_hash':digest(initial),'final_hash':digest(w.state()),
             'rows':rows}
    if history:
        outcome.update({'initial_state':initial,'final_state':w.state(),
                        'events':events,'last_event_hash':previous})
    return outcome


def matched_sequence(stages,pattern,first):
    return gate_symbols(stages,pattern,first)


def run_controls():
    # Exact lookup vs legacy addressed-gate protocol; both use the same native laws.
    from g022_packets import run as addressed_run
    lengths=(8,12,32,64)
    comparisons=[]
    for n in lengths:
        for pattern,first in product(('alternating','uniform'),ALPHABET):
            word=matched_sequence(n,pattern,first)
            actual=run(word,stages=n,pattern=pattern,first_symbol=first)
            old=addressed_run(n,rounds=n,pattern=pattern,first_symbol=first)
            assert actual['all_processed'] and actual['successful_responses']==n
            assert actual['final_hash']==old['final_hash']
            assert [r['gate'] for r in actual['rows']]==[r['gate'] for r in old['rows']]
            comparisons.append({'stages':n,'pattern':pattern,'first':first,
                'responses':actual['successful_responses'],'rewrites':actual['rewrites'],
                'same_final_hash_as_addressed':True})
    return comparisons


def exhaustive_words(rounds=7):
    """All 2**7 input words, in each of four fixed, prebuilt gate languages."""
    words=list(product(ALPHABET,repeat=rounds))
    outcomes=[];stops=Counter();successes=[]
    for pattern,first in product(('alternating','uniform'),ALPHABET):
        for word in words:
            o=run(word,stages=rounds+1,pattern=pattern,first_symbol=first)
            passed=o['seven_continuous'] and o['all_processed'] and o['future_socket']
            outcomes.append({'pattern':pattern,'first':first,'word':''.join(x[0] for x in word),
                             'responses':o['successful_responses'],
                             'processed':o['processed'],'passed':passed,'stop':o['stopped']})
            if passed: successes.append({'pattern':pattern,'first':first,'word':list(word)})
            stops[o['stopped'] or 'complete']+=1
    return {'rounds':rounds,'arms':4,'attempts':len(outcomes),
            'successful_words':successes,'success_count':len(successes),
            'halt_reasons':dict(sorted(stops.items())),
            'round_success_distribution':dict(sorted(Counter(row['responses'] for row in outcomes).items())),
            'details':outcomes}


def relabel_controls():
    output=[]
    for pattern,first in product(('alternating','uniform'),ALPHABET):
        word=matched_sequence(8,pattern,first)[:7]
        original=run(word,pattern=pattern,first_symbol=first)
        expected=[(x['before'],x['after'],x['rules'],x['receiver_mutable']) for x in original['rows']]
        count=0
        for seed in range(64):
            w=run(word,pattern=pattern,first_symbol=first,relabel_seed=100000+seed)
            actual=[(x['before'],x['after'],x['rules'],x['receiver_mutable']) for x in w['rows']]
            count+=actual==expected and w['future_socket']
        output.append({'pattern':pattern,'first':first,'total':64,'passed':count})
    return output


def scheduler_controls():
    results=[]
    for pattern,first in product(('alternating','uniform'),ALPHABET):
        word=matched_sequence(8,pattern,first)[:7]
        expected=run(word,pattern=pattern,first_symbol=first)
        sig=[(r['rules'],r['after']) for r in expected['rows']]
        for scheduler in ('min','max','random'):
            for seed in range(8):
                outcome=run(word,pattern=pattern,first_symbol=first,
                            scheduler=scheduler,scheduler_seed=seed)
                passed=outcome['future_socket'] and [(r['rules'],r['after']) for r in outcome['rows']]==sig
                results.append({'pattern':pattern,'first':first,
                   'scheduler':scheduler,'seed':seed,'passed':passed})
    return {'trials':len(results),'passed':sum(x['passed'] for x in results),'details':results}


def fixed_physical_socket_control():
    outcomes=[]
    for first in ALPHABET:
        w,r,p,t,gates,types=build(8,first_symbol=first)
        node=gates[0];native=drain(w)
        assert native==[]
        inject(w,node,first,loop=True)
        rules=drain(w)
        assert node not in w.agents
        assert resolve_socket(w,r) is not None
        outcomes.append({'socket_initial_agent':node,'type':first,
                         'consumed_first_rewrite':node not in w.agents,
                         'rules':rules,'same_physical_socket_survives':node in w.agents,
                         'next_physical_socket':resolve_socket(w,r)[0]})
    return outcomes


def experiment():
    baseline=run_controls()
    exhaustive=exhaustive_words()
    relabel=relabel_controls()
    scheduling=scheduler_controls()
    physical=fixed_physical_socket_control()
    return {'experiment':'G-023','claimed_result':'receiver-relative external source resolution, NOT a universal fixed socket',
            'addressed_comparisons':baseline,'exhaustive_binary_words':exhaustive,
            'relabels':relabel,'schedulers':scheduling,'physical_port_controls':physical,
            'founding_kernel_changed':False}


def archives():
    cases=[('alternating_gamma',run(matched_sequence(8,'alternating','gamma')[:7],history=True)),
           ('uniform_delta',run(matched_sequence(8,'uniform','delta')[:7],
                                   pattern='uniform',first_symbol='delta',history=True)),
           ('mismatched_delta',run(['delta','gamma','delta'],history=True)),
           ('twelve_stages',run(matched_sequence(12,'alternating','delta'),stages=12,
                       pattern='alternating',first_symbol='delta',history=True))]
    return {'experiment':'G-023','worlds':[{'name':name,'result':data} for name,data in cases]}

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('command',choices=('experiment','archive'))
    ap.add_argument('--out',default=None);a=ap.parse_args()
    data=experiment() if a.command=='experiment' else archives()
    file=Path(a.out or ('g023_report.json' if a.command=='experiment' else 'g023_archive.json'))
    file.write_text(json.dumps(data,sort_keys=True,indent=2)+'\n')
    print(json.dumps({'command':a.command,'output':str(file),'worlds':len(data.get('worlds',[]))},sort_keys=True))
