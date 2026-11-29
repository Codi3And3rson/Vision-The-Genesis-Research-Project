"""Genesis G-015: persistent live-world input/output EVENTS, not snapshot potential.

The original six native rewrite rules are untouched. A live event is emitted by
an *external passive observer* only when a native, new-resource-derived rewrite
changes an output-anchored, port-aware, radius-2 observation. Contacts/supplies
alone are never output events. The observer does not alter the graph.

Actual experimenter-supplied inputs enter an unreset persistent world. Separate
counterfactual forks from the state at each round are used solely for causal
controls; they are not counted as additional rounds of one lived trajectory.
"""
from __future__ import annotations
import argparse, json, random
from pathlib import Path
from collections import deque
from genesis_bridge import BridgeWorld, seed_141, OUTPUT
from genesis_invariant import h
from genesis_kernel import digest, canonical, ARITY
from g011_reuse import output_observation


def near_output(u, pair, anchor, radius=2):
    target=anchor[0]
    if target not in u.agents: return False
    seen=set(pair); frontier=list(pair)
    for _ in range(radius):
        if target in seen:return True
        nxt=[]
        for n in frontier:
            if n not in u.agents:continue
            for p in range(ARITY[u.agents[n]]+1):
                edge=u.wires.get((n,p))
                if edge and edge[0] not in seen:seen.add(edge[0]);nxt.append(edge[0])
        frontier=nxt
    return target in seen


def pulse(state, material, *, anchor=OUTPUT, supply=True, contact=True, events=5, rewrites_per_event=8, trace=False):
    """Advance one world segment, emitting a passive detector log on native rewrites."""
    world=BridgeWorld.load(state)
    born=set()
    messages=[]
    history=[]
    initial_sensor=output_observation(world.u,anchor,radius=2)
    start_rewrites=world.rewrites
    start_contacts=world.contacts
    if supply:
        e=world.supply(material)
        born.add(e['node'])
        history.append(e)
    for t in range(events):
        if world.u.fuel<=0:break
        world.contact_enabled=bool(contact)
        c=world.encounter()
        history.append(c)
        for j in range(rewrites_per_event):
            if world.u.fuel<=0:break
            pair=world.active_pair()
            if pair is None:break
            influenced=bool(born.intersection(pair))
            near=near_output(world.u,pair,anchor,radius=2)
            before=output_observation(world.u,anchor,radius=2)
            previous=set(world.u.agents)
            try: rw=world.rewrite(pair)
            except RuntimeError as exc:
                if 'capacity' in str(exc):break
                raise
            after=output_observation(world.u,anchor,radius=2)
            # Resource lineage enters a new node only through a native rewrite.
            born.difference_update(previous-set(world.u.agents))
            if influenced:born.update(set(world.u.agents)-previous)
            history.append(rw)
            # All actual observer changes are logged, including endogenous ones.
            # Resource ancestry is an extra causal criterion, not the definition
            # of an event: otherwise no-resource controls trivially emit zero.
            if near and before!=after:
                messages.append({'event':len(history), 'rule':rw['rule'],
                                 'sensor_before':digest(before),
                                 'sensor_after':digest(after),
                                 'resource_derived':influenced,
                                 'anchor_survives':after['present']})
    final_sensor=output_observation(world.u,anchor,radius=2)
    result={'material':material if supply else None,'contact':bool(contact),
            'output_events':messages,
            'output_signature':[[m['rule'],m['sensor_after']] for m in messages],
            'derived_events':sum(int(m['resource_derived']) for m in messages),
            'sensor_initial':initial_sensor,'sensor_final':final_sensor,
            'anchor_survives':final_sensor['present'],
            'contacts':world.contacts-start_contacts, 'rewrites':world.rewrites-start_rewrites,
            'state_hash':digest(world.state()), 'state':world.state()}
    if trace: result['trace']=history
    return result


def one_round(state, *, anchor=OUTPUT, live_input='gamma'):
    """Both alternate-input and sham/isolated controls begin at SAME pre-input state."""
    gamma=pulse(state,'gamma',anchor=anchor)
    delta=pulse(state,'delta',anchor=anchor)
    no_material=pulse(state,'gamma',anchor=anchor,supply=False)
    no_contact=pulse(state,'gamma',anchor=anchor,contact=False)
    real={'gamma':gamma,'delta':delta}[live_input]
    return {'responses':{k: {'signature':v['output_signature'],
                              'events':len(v['output_events']),
                              'derived_events':v['derived_events'],
                              'anchor_survives':v['anchor_survives'],
                              'contacts':v['contacts'],'rewrites':v['rewrites']}
                         for k,v in [('gamma',gamma),('delta',delta),('no_material',no_material),('no_contact',no_contact)]},
            'differential':gamma['output_signature']!=delta['output_signature'] and bool(gamma['output_events']) and bool(delta['output_events']),
            'causal':bool(gamma['output_events']) and bool(delta['output_events']) and
                     gamma['derived_events']>0 and delta['derived_events']>0 and
                     gamma['anchor_survives'] and delta['anchor_survives'] and
                     gamma['output_signature']!=no_material['output_signature'] and
                     gamma['output_signature']!=no_contact['output_signature'] and
                     delta['output_signature']!=no_material['output_signature'] and
                     delta['output_signature']!=no_contact['output_signature'],
            'live_input':live_input,'live_state':real['state']}


def evaluate(damage:int,seed:int, *, rounds=4, input_sequence=('gamma','delta','gamma','delta'), trace=False):
    if rounds>len(input_sequence):raise ValueError('Input sequence too short')
    x=BridgeWorld.setup(seed_141(),damage,seed)
    state=x.state()
    records=[]
    for i in range(rounds):
        result=one_round(state, live_input=input_sequence[i])
        r={'round':i+1,'input':input_sequence[i], 'responses':result['responses'],
           'differential':result['differential'],'causal':result['causal'],
           'live_hash':digest(result['live_state'])}
        records.append(r);state=result['live_state']
    good=[r['causal'] and r['differential'] and r['responses'][r['input']]['anchor_survives']
          for r in records]
    return {'damage':damage,'seed':seed,'rounds':records,'passing':good,
            'two_consecutive':any(good[i] and good[i+1] for i in range(len(good)-1)),
            'three_consecutive':any(all(good[i:i+3]) for i in range(len(good)-2)),
            'all_four':all(good),'live_final_hash':digest(state),
            **({'live_final_state':state} if trace else {})}


def screen(start:int=0, seeds:int=64, damages=(1,3,4,5), rounds:int=4):
    rows=[evaluate(d,s,rounds=rounds) for d in damages for s in range(start,start+seeds)]
    return {'parameters':{'start':start,'seeds':seeds,'damages':list(damages),'rounds':rounds,
            'input_sequence':['gamma','delta','gamma','delta'][:rounds],
            'events_per_input':5, 'max_native_rewrites_per_encounter':8, 'sensor_radius':2},
            'counts':{'trials':len(rows),'any_live_causal':sum(any(r['passing']) for r in rows),
                      'two_consecutive':sum(r['two_consecutive'] for r in rows),
                      'three_consecutive':sum(r['three_consecutive'] for r in rows),
                      'all_four':sum(r['all_four'] for r in rows),
                      'first_round_differential':sum(r['rounds'][0]['differential'] for r in rows),
                      'first_round_causal':sum(r['rounds'][0]['causal'] for r in rows)},
            'positives':[r for r in rows if r['two_consecutive']], 'rows':rows}


def label_checks(damage,seed,count=16):
    """Relabel node IDs and output anchor, keeping physical port marks unchanged."""
    base=BridgeWorld.setup(seed_141(),damage,seed)
    reference=evaluate(damage,seed)['rounds']
    bad=[]
    for k in range(count):
        x,mapping=base.relabel(k)
        anchor=mapping[OUTPUT[0]],OUTPUT[1]
        state=x.state()
        for index,material in enumerate(('gamma','delta','gamma','delta')):
            r=one_round(state, anchor=anchor,live_input=material)
            signatures={n:q['signature'] for n,q in r['responses'].items()}
            expected={n:q['signature'] for n,q in reference[index]['responses'].items()}
            if signatures!=expected or r['causal']!=reference[index]['causal'] or r['differential']!=reference[index]['differential']:
                bad.append(k);break
            state=r['live_state']
    return {'tested':count,'passed':count-len(bad),'failed_seeds':bad}


def verify_report(path):
    old=json.loads(Path(path).read_text())
    p=old['parameters'];fresh=screen(p['start'],p['seeds'],p['damages'],p['rounds'])
    if fresh!=old:raise AssertionError('Report recomputation differs')
    return {'verified':True,'counts':fresh['counts']}

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('command',choices=['screen','verify']);ap.add_argument('--start',type=int,default=0);ap.add_argument('--seeds',type=int,default=64);ap.add_argument('--output',default='g015_exploration.json');ap.add_argument('--damages',type=int,nargs='+',default=[1,3,4,5]);args=ap.parse_args()
    if args.command=='verify': print('VERIFIED',canonical(verify_report(args.output)))
    else:
        report=screen(args.start,args.seeds,args.damages)
        Path(args.output).write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
        print('G015',canonical(report['counts']))
