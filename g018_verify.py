"""G-018 independent statistical recomputation and source-integrity verification."""
from __future__ import annotations
import argparse,hashlib,json
from pathlib import Path
from genesis_kernel import Universe
from g018_search import initial,run,screen,counterfactual
from g018_replay import verify as verify_events,WITNESSES

COHORTS=('primary_13','holdout_13','primary_9','holdout_9','control_single_13','control_farthest_13')

def relabel_checks(size,index, count=64):
    import random
    u,anchor=initial(index,size=size)
    ref=run(u,anchor,'dddddd',source_policy='nearest',readout='dual')
    expected=[r.get('after') for r in ref['rounds']]
    failures=[]
    for seed in range(count):
        ids=sorted(u.agents);mapping_ids=ids[:]
        random.Random(40000+seed).shuffle(mapping_ids)
        m=dict(zip(ids,mapping_ids))
        v=Universe(capacity=u.capacity,fuel=u.fuel,tick=u.tick,next_id=u.next_id)
        v.agents={m[n]:s for n,s in u.agents.items()}
        for x,y in u.wires.items():
            if x<y:v.connect((m[x[0]],x[1]),(m[y[0]],y[1]))
        v.validate()
        ans=run(v,(m[anchor[0]],anchor[1]),'dddddd',source_policy='nearest',readout='dual')
        if [r.get('after') for r in ans['rounds']]!=expected:failures.append(seed)
    return {'checked':count,'passed':count-len(failures),'failures':failures}


def summary_witnesses():
    data={}
    for size,index in WITNESSES:
        u,receiver=initial(index,size=size)
        result=run(u,receiver,'dddddd',source_policy='nearest',readout='dual',trace=True)
        counter=counterfactual(u,receiver,'dddd',source_policy='nearest',readout='dual')
        schedules={}
        for kind in ('min','max','random'):
            for s in (range(8) if kind=='random' else [0]):
                alt=run(u,receiver,'dddddd',source_policy='nearest',readout='dual',scheduler=kind,rng_seed=s)
                schedules[f'{kind}-{s}']={'changes':alt['changes'],'receiver_survives':alt['receiver_survives'],
                     'same_output_sequence':([r.get('after') for r in alt['rounds']]==[r.get('after') for r in result['rounds']])}
        data[str(index)]={'size':size,'receiver_port':list(receiver),'initial_hash':result['initial_state']['format']+' '+__import__('genesis_kernel').digest(result['initial_state']),
              'relabel':relabel_checks(size,index),
              'scheduling':schedules,
              'actual_delta_rounds':result['rounds'],
              'alternative_input_checks':counter,
              'receiver_survives_six_pulses':result['receiver_survives'],
              'receiver_changes_six_pulses':result['changes'],
              'native_rewrites_six_pulses':sum(r.get('native_rewrites',0) for r in result['rounds']),
              'all_first_four_distinguishable':all(c['distinct_from_alternatives'] for c in counter),
              'fifth_and_sixth_unchanged':all(not r['receiver_changed'] for r in result['rounds'][4:])}
    return data


def verify(root='.',fast=False):
    root=Path(root)
    import genesis_kernel
    hashes=json.loads((root/'g018_source_manifest.json').read_text())
    for file,sha in hashes['inherited_python'].items():
        if hashlib.sha256((root/file).read_bytes()).hexdigest()!=sha:raise AssertionError('Inherited source changed '+file)
    if hashlib.sha256((root/'genesis_kernel.py').read_bytes()).hexdigest()!=hashes['original_kernel_sha256']:
        raise AssertionError('Kernel modified')
    assert verify_events(json.loads((root/'g018_event_archive.json').read_text()))==json.loads((root/'g018_verification_counts.json').read_text())['events']
    assert summary_witnesses()==json.loads((root/'g018_witnesses.json').read_text())
    outputs={'inherited_python':len(hashes['inherited_python']),'witnesses':len(WITNESSES),'archive':True}
    if not fast:
        for name in COHORTS:
            expected=json.loads((root/f'g018_{name}.json').read_text())
            result=screen(**expected['parameters'])
            if expected!=result:raise AssertionError('Cohort mismatch '+name)
            outputs[name]=result['stats']
    return outputs

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('command',choices=('verify','witnesses'))
    ap.add_argument('--fast',action='store_true');args=ap.parse_args()
    if args.command=='witnesses':print(json.dumps(summary_witnesses(),sort_keys=True))
    else:print(json.dumps(verify(fast=args.fast),sort_keys=True))
