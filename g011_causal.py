"""G-011 stringent repeated causal-transduction assay (experiment, not evidence of life).

At every round, fork the *same current living state* into gamma, delta,
no-material, and no-contact controls. An independent gamma branch becomes
the next actual living state, without resetting to the starting network.
Readout is a passive 2-hop port-aware observation, not destructive output loss.
Reject passive symbol echo by requiring a native rewrite with supplied ancestry.
"""
from __future__ import annotations
import argparse,json
from pathlib import Path
from genesis_bridge import BridgeWorld, seed_141, INPUT, OUTPUT
from genesis_kernel import canonical,digest
from collections import deque
from g011_reuse import output_observation


def distance(u, src, dst):
    if src not in u.agents or dst not in u.agents:return None
    queue=deque([(src,0)]);seen={src}
    while queue:
        node,d=queue.popleft()
        if node==dst:return d
        for i in range(3):
            neighbor=u.wires.get((node,i))
            if neighbor is None:continue
            v=neighbor[0]
            if v not in seen:seen.add(v);queue.append((v,d+1))
    return None


def one_pulse(state, material, *, contact=True, supply=True, events_per_pulse=5,
              steps_per_event=8, output_anchor=OUTPUT, trace=False):
    x=BridgeWorld.load(state)
    origin={n:False for n in x.u.agents}
    activities=[];mixed=0;near_mixed=0;events=[]
    if supply:
        ev=x.supply(material);origin[ev['node']]=True;events.append(ev)
    before=output_observation(x.u,output_anchor)
    for i in range(events_per_pulse):
        if x.u.fuel==0:break
        # no-contact treatment retains the same time/fuel, without an extra tick.
        x.contact_enabled=contact
        encounter=x.encounter()
        activities.append(encounter);events.append(encounter)
        for _ in range(steps_per_event):
            pair=x.active_pair()
            if pair is None or x.u.fuel==0:break
            prev=set(x.u.agents)
            from_new=origin.get(pair[0],False) or origin.get(pair[1],False)
            near_output=any((distance(x.u,n,output_anchor[0]) is not None and
                             distance(x.u,n,output_anchor[0])<=2) for n in pair)
            try:
                ev=x.rewrite(pair)
            except RuntimeError as exc:
                if 'capacity' in str(exc):break
                raise
            events.append(ev)
            if from_new:
                mixed+=1
                if near_output:near_mixed+=1
            for n in prev-set(x.u.agents):origin.pop(n,None)
            for n in set(x.u.agents)-prev:origin[n]=from_new
    after=output_observation(x.u,output_anchor)
    return {'after':after,'before':before,'state':x.state(),'mixed':mixed,'near_mixed':near_mixed,
            'contacts':x.contacts,'rewrites':x.rewrites, 'nodes':len(x.u.agents),
            'active':len(x.u.active_pairs()),'new_ancestry_remaining':sum(origin.values()),
            **({'events':events} if trace else {})}


def evaluate(damage, seed, rounds=3):
    current=BridgeWorld.setup(seed_141(),damage,seed).state()
    observations=[]
    for r in range(rounds):
        gamma=one_pulse(current,'gamma')
        delta=one_pulse(current,'delta')
        sham=one_pulse(current,'gamma',supply=False)
        isolated=one_pulse(current,'gamma',contact=False)
        # Both inputs must be incorporated through native mixed rewriting.
        valid=(gamma['after']['present'] and delta['after']['present'] and
              gamma['after']!=delta['after'] and
              gamma['after']!=sham['after'] and gamma['after']!=isolated['after'] and
              gamma['mixed']>0 and delta['mixed']>0 and
              gamma['near_mixed']>0 and delta['near_mixed']>0)
        observations.append({'round':r+1,'valid':valid,
                    'different_inputs':gamma['after']!=delta['after'],
                    'gamma_mixed':gamma['mixed'],'delta_mixed':delta['mixed'],
                    'gamma_near_mixed':gamma['near_mixed'],'delta_near_mixed':delta['near_mixed'],
                    'gamma_sham_diff':gamma['after']!=sham['after'],
                    'gamma_isolated_diff':gamma['after']!=isolated['after'],
                    'both_anchor_survive':gamma['after']['present'] and delta['after']['present'],
                    'gamma_contacts':gamma['contacts'],'gamma_active_pairs':gamma['active']})
        current=gamma['state']
    return {'damage':damage,'seed':seed,'rounds':observations,
            'repeat_2':sum(x['valid'] for x in observations)>=2,
            'consecutive_2':any(observations[i]['valid'] and observations[i+1]['valid']
                                for i in range(len(observations)-1)),
            'repeat_3':all(x['valid'] for x in observations),
            'final_hash':digest(current)}


def screen(start=0,seeds=256,damages=(1,3,4,5)):
    rows=[]
    for damage in damages:
        for seed in range(start,start+seeds):
            rows.append(evaluate(damage,seed))
    return {'parameters':{'start':start,'seeds':seeds,'damages':list(damages)},
            'counts':{'trials':len(rows),'at_least_one_causal_round':sum(any(q['valid'] for q in r['rounds']) for r in rows),
                      'repeat_2':sum(r['repeat_2'] for r in rows),
                      'consecutive_2':sum(r['consecutive_2'] for r in rows),
                      'repeat_3':sum(r['repeat_3'] for r in rows),
                      'two_input_differences_round_1':sum(r['rounds'][0]['different_inputs'] for r in rows),
                      'mixed_rewrite_both_inputs_round_1':sum(r['rounds'][0]['gamma_mixed']>0 and r['rounds'][0]['delta_mixed']>0 for r in rows)},
            'positive':[r for r in rows if r['repeat_2']],
            'rows':rows}

def label_checks(damage=1,seed=1,count=64):
    """Bookkeeping relabeling must not alter physical response."""
    base=BridgeWorld.setup(seed_141(),damage,seed)
    output_base=OUTPUT
    base_results=[]
    current=base.state()
    for i in range(3):
        v=one_pulse(current,'gamma')
        base_results.append({'after':v['after'],'mixed':v['mixed'],
                             'near_mixed':v['near_mixed'],'contacts':v['contacts']})
        current=v['state']
    failed=[]
    for i in range(count):
        relabeled,mapping=base.relabel(i)
        state=relabeled.state();output=(mapping[OUTPUT[0]],OUTPUT[1]);observations=[]
        for j in range(3):
            v=one_pulse(state,'gamma',output_anchor=output)
            observations.append({'after':v['after'],'mixed':v['mixed'],
                                'near_mixed':v['near_mixed'],'contacts':v['contacts']})
            state=v['state']
        if observations!=base_results:failed.append(i)
    return {'tested':count,'passed':count-len(failed),'failures':failed}


def archive_witness(db_path, damage=1,seed=1):
    """Persist sequential single-world witnesses; probes never reset a live run."""
    from genesis_bridge import BridgeArchive
    output={}
    with BridgeArchive(db_path) as archive:
        for name,material,supply,contact in [('gamma','gamma',True,True),
                                              ('delta','delta',True,True),
                                              ('sham','gamma',False,True),
                                              ('isolated','gamma',True,False)]:
            x=BridgeWorld.setup(seed_141(),damage,seed,contact=contact)
            archive.initialize(name,x)
            rounds=[]
            for i in range(3):
                v=one_pulse(x.state(),material,contact=contact,supply=supply,trace=True)
                for ev in v['events']:
                    assert archive.apply(x,ev)==ev
                    archive.commit(name,x,ev)
                assert x.state()==v['state']
                rounds.append({'round':i+1,'observation':v['after'],
                               'mixed':v['mixed'],'near_mixed':v['near_mixed'],
                               'contacts':v['contacts'],'state_hash':digest(x.state()),
                               'event_seq':archive.db.execute("SELECT MAX(seq) FROM events WHERE name=?",(name,)).fetchone()[0]})
            output[name]={'rounds':rounds,'archive':archive.verify(name)}
    return output


def verify_archive(db_path,records):
    from genesis_bridge import BridgeArchive
    with BridgeArchive(db_path) as a:
        result={name:a.verify(name) for name in records}
    if result!={name:r['archive'] for name,r in records.items()}:
        raise AssertionError('Archived witnesses differ')
    for name,record in records.items():
        material='delta' if name=='delta' else 'gamma'
        contact=name!='isolated';supply=name!='sham'
        current=BridgeWorld.setup(seed_141(),1,1,contact=contact).state()
        for round_record in record['rounds']:
            trial=one_pulse(current,material,contact=contact,supply=supply)
            if (canonical(round_record['observation'])!=canonical(trial['after']) or
                round_record['mixed']!=trial['mixed'] or
                round_record['near_mixed']!=trial['near_mixed'] or
                round_record['contacts']!=trial['contacts'] or
                round_record['state_hash']!=digest(trial['state'])):
                raise AssertionError('Witness observation report not reproducible')
            current=trial['state']
    with BridgeArchive(db_path) as a:
        for name,record in records.items():
            for round_record in record['rounds']:
                row=a.db.execute('SELECT state_hash FROM events WHERE name=? AND seq=?',
                      (name,round_record['event_seq'])).fetchone()
                if not row or row[0]!=round_record['state_hash']:
                    raise AssertionError('Round-state provenance mismatch')
    return {'verified':True,'worlds':len(result)}

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--seeds',type=int,default=256);p.add_argument('--start',type=int,default=0);p.add_argument('--output',default='causal_screen.json');a=p.parse_args()
    report=screen(a.start,a.seeds);report['checksum']=digest(report)
    Path(a.output).write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
    print('G011_CAUSAL',canonical(report['counts']))
