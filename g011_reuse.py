"""G-011: non-destructive, sequential output observation.

Readout = port-aware, rooted 2-hop *observable* at an existing output
agent. It does NOT expose graph IDs, global agent count or contact marks.
Inputs arrive via the same general G-010 experimental contact law.
Controls use separate worlds, but each sequence is evaluated on ONE world;
no restoration, snapshots or probe-world rewinds occur between pulses.
"""
from __future__ import annotations
import json, hashlib, random, argparse
from collections import deque
from pathlib import Path
from genesis_bridge import BridgeWorld, INPUT, OUTPUT, seed_141
from genesis_resilience import apply_intervention
from genesis_kernel import canonical, digest, ARITY


def output_observation(u, output=OUTPUT, radius=2):
    """Local read-only graph observation, invariant to bookkeeping IDs.

    Multiset of edge/port types by minimum graph distance from the output.
    This is a lossy observable, not a canonical graph signature.
    """
    node,port=output
    if node not in u.agents:
        return {'present':False, 'free':False, 'shells':[]}
    adjacent={n:set() for n in u.agents}
    for a,b in u.wires.items():adjacent[a[0]].add(b[0])
    distances={node:0};q=deque([node])
    while q:
        n=q.popleft()
        if distances[n]>=radius:continue
        for nxt in adjacent[n]:
            if nxt not in distances:distances[nxt]=distances[n]+1;q.append(nxt)
    shells=[]
    for hop in range(radius+1):
        entries=[]
        for n,d in distances.items():
            if d!=hop:continue
            pstate=[]
            for p in range(ARITY[u.agents[n]]+1):
                other=u.wires.get((n,p))
                pstate.append(('free',p) if other is None else
                    ('wire',p,other[1],u.agents[other[0]],distances.get(other[0],radius+1)-hop))
            entries.append((u.agents[n],tuple(pstate)))
        shells.append(sorted(entries,key=repr))
    return {'present':True,'free':output not in u.wires,'shells':shells}


def run_sequence(damage=1,seed=8,materials=('gamma','gamma','gamma'),contact=True,supply=True,
                 events_per_pulse=5,steps_per_event=8,after_damage=None,trace=False):
    x=BridgeWorld.setup(seed_141(),damage,seed,contact=contact)
    states=[];events=[];material_origins={n:False for n in x.u.agents}
    records=[]
    for idx,material in enumerate(materials):
        if after_damage is not None and idx==after_damage[0]:
            node=after_damage[1]
            if node in x.u.agents and node not in (INPUT[0],OUTPUT[0]):
                x.u=apply_intervention(x.u,{'kind':'remove_node','node':node})
                for p in list(x.marks):
                    if p[0] not in x.u.agents:del x.marks[p]
                for n in list(x.locations):
                    if n not in x.u.agents:del x.locations[n]
                material_origins.pop(node,None)
                x.validate()
                events.append({'action':'damage','node':node})
            else:events.append({'action':'damage_skipped','node':node})
        before=output_observation(x.u)
        evs=[]
        if supply:
            ev=x.supply(material); evs.append(ev);material_origins[ev['node']]=True
        start_rewrites=x.rewrites;start_contacts=x.contacts
        for _ in range(events_per_pulse):
            if x.u.fuel==0:break
            evs.append(x.encounter())
            for _ in range(steps_per_event):
                pair=x.active_pair()
                if pair is None or x.u.fuel==0:break
                previous=set(x.u.agents)
                derived=any(material_origins.get(n,False) for n in pair)
                try:ev=x.rewrite(pair)
                except RuntimeError as error:
                    if 'capacity' in str(error):break
                    raise
                evs.append(ev)
                for old in previous-set(x.u.agents):material_origins.pop(old,None)
                for new in set(x.u.agents)-previous:material_origins[new]=derived
        observation=output_observation(x.u)
        records.append({'pulse':idx+1,'input':material if supply else None,
                'before':before,'after':observation,'output_survives':observation['present'],
                'rewrites':x.rewrites-start_rewrites,'contacts':x.contacts-start_contacts,
                'agents':len(x.u.agents),'active_pairs':len(x.u.active_pairs()),
                'supplied_descendants':sum(material_origins.values())})
        events.extend(evs)
        if trace:states.append(x.state())
    result={'damage':damage,'seed':seed,'materials':list(materials),'supply':supply,'contact':contact,
            'records':records,'all_outputs_survive':all(p['output_survives'] for p in records),
            'post_pulse_observations':[p['after'] for p in records],
            'final_state_hash':digest(x.state()),'final_state':x.state() if trace else None}
    if trace:result.update(initial_state=BridgeWorld.setup(seed_141(),damage,seed,contact=contact).state(),events=events,states=states)
    return result


def measure_pair(damage,seed,inputs_a=('gamma','gamma','gamma'),inputs_b=('delta','delta','delta')):
    aa=run_sequence(damage,seed,inputs_a)
    bb=run_sequence(damage,seed,inputs_b)
    sham=run_sequence(damage,seed,inputs_a,supply=False)
    isolated=run_sequence(damage,seed,inputs_a,contact=False)
    # Strict: BOTH independently evolving worlds retain the output and respond
    # on at least two pulses, with a LOCAL difference (not whole-graph size).
    distinguish=[i for i,(a,b) in enumerate(zip(aa['post_pulse_observations'],bb['post_pulse_observations'])) if a!=b]
    change_against_sham=[i for i,(a,b) in enumerate(zip(aa['post_pulse_observations'],sham['post_pulse_observations'])) if a!=b]
    change_against_isolated=[i for i,(a,b) in enumerate(zip(aa['post_pulse_observations'],isolated['post_pulse_observations'])) if a!=b]
    valid=(aa['all_outputs_survive'] and bb['all_outputs_survive'] and
           len(distinguish)>=2 and len(change_against_sham)>=2 and len(change_against_isolated)>=2
           and aa['records'][1]['contacts']>0 and aa['records'][2]['contacts']>0
           and aa['records'][1]['rewrites']>0 and aa['records'][2]['rewrites']>0)
    return {'damage':damage,'seed':seed,'valid':valid,'distinguish_pulses':distinguish,
            'sham_different_pulses':change_against_sham,'isolated_different_pulses':change_against_isolated,
            'a_contacts':[r['contacts'] for r in aa['records']],
            'a_rewrites':[r['rewrites'] for r in aa['records']],
            'a_agents':[r['agents'] for r in aa['records']],
            'a_survives':aa['all_outputs_survive'],'b_survives':bb['all_outputs_survive']}


def screen(n_seeds=128,damages=(1,3,4,5),seed_start=0):
    rows=[]
    for damage in damages:
        for seed in range(seed_start,seed_start+n_seeds):
            rows.append(measure_pair(damage,seed))
    return {'parameters':{'n_seeds':n_seeds,'seed_start':seed_start,'damages':list(damages),
                           'inputs_a':['gamma']*3,'inputs_b':['delta']*3},
            'counts':{'trials':len(rows),'strict_reusable':sum(r['valid'] for r in rows),
                      'both_survive':sum(r['a_survives'] and r['b_survives'] for r in rows),
                      'two_distinguishing':sum(len(r['distinguish_pulses'])>=2 for r in rows),
                      'second_and_third_contacts':sum(r['a_contacts'][1]>0 and r['a_contacts'][2]>0 for r in rows),
                      'second_and_third_rewrites':sum(r['a_rewrites'][1]>0 and r['a_rewrites'][2]>0 for r in rows)},
            'positive':[r for r in rows if r['valid']], 'rows':rows}

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--seeds',type=int,default=128);p.add_argument('--start',type=int,default=0);p.add_argument('--output',default='reuse_report.json');a=p.parse_args()
    z=screen(a.seeds,seed_start=a.start);z['checksum']=digest(z)
    Path(a.output).write_text(json.dumps(z,indent=2,sort_keys=True)+'\n')
    print('G011',canonical(z['counts']))
