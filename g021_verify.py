"""G-021 independent verifier: reconstruct event histories and audit delivered files.

Verification logic intentionally does not call g021_cascades.replay; it follows
stored event actions and compares the native symbolic output with archived data.
Use --full to recompute complete experimental summary from definitions.
"""
from __future__ import annotations
import argparse
import hashlib
import json
from pathlib import Path
from collections import Counter

from genesis_kernel import Universe, digest
from g016_port import token
from g019_invariants import port_class

ROOT=Path(__file__).resolve().parent
EXPECTED_KERNEL='67ae1afcbac32ca8d6422c95c331dfda5bba367cda8d6d4cfd2b85b9cec1ace2'


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def verify_history(history):
    world=Universe.from_state(history['initial_state'])
    receiver=history['receiver']
    initial_events=world.active_pairs()
    if history['mode']=='native':
        assert len(initial_events)==1
    else:
        assert history['mode']=='contact' and not initial_events
    prev=digest({'g021':'genesis-initial','state_hash':digest(world.state())})
    events=history['events']
    rewritten=0
    contacted=0
    observations=[]
    for event in events:
        assert event['previous_event_hash']==prev
        plain={k:v for k,v in event.items() if k not in ('previous_event_hash','event_hash')}
        assert event['event_hash']==digest({'previous_event_hash':prev,'payload':plain})
        a,b=event['pair']
        if event['type']=='external_contact':
            assert history['mode']=='contact'
            assert not world.active_pairs()
            assert token(world,(receiver,1))==history['records'][contacted]['before']
            world.connect((a,0),(b,0))
            assert token(world,(receiver,1))==history['records'][contacted]['before']
            contacted+=1
        elif event['type']=='native_rewrite':
            assert world.active_pairs()==[tuple(sorted((a,b)))]
            expected_record=history['records'][rewritten]
            before=token(world,(receiver,1))
            assert before==expected_record['before']
            assert port_class(world,receiver,1)=='mutable_auxiliary'
            rule=world.rewrite(a,b)
            assert rule==event['rule']==expected_record['rule']
            after=token(world,(receiver,1))
            assert after==expected_record['after'] and before!=after
            assert port_class(world,receiver,1)=='mutable_auxiliary'
            assert receiver in world.agents
            assert not world.active_pairs() if history['mode']=='contact' else True
            observations.append(after)
            rewritten+=1
        else:
            raise AssertionError('Unknown event type')
        assert event['state_hash']==digest(world.state())
        prev=event['event_hash']
    assert rewritten==history['stages']
    assert contacted==(history['stages'] if history['mode']=='contact' else 0)
    assert world.state()==history['final_state']
    assert digest(world.state())==history['final_hash']
    assert prev==history['last_event_hash']
    assert len(world.agents)==2
    assert port_class(world,receiver,1)=='mutable_auxiliary'
    return {'mode':history['mode'],'stages':history['stages'],
            'native_rewrites':rewritten,'external_contacts':contacted,
            'events':len(events),'verified':True}


def verify_archive(path=ROOT/'g021_archive.json'):
    saved=json.loads(Path(path).read_text())
    histories=saved['histories']
    result=[verify_history(h) for h in histories]
    assert len(result)==4
    for h,r in zip(histories,result):
        expected={'verified':True,'native_rewrites':r['native_rewrites'],
                  'external_contacts':r['external_contacts'],
                  'events':r['events'],'final_hash':h['final_hash']}
        assert expected in saved['self_checks']
    return result


def verify_source():
    expected=json.loads((ROOT/'SOURCE_INTEGRITY_0_20.txt').read_text())
    actual_names=sorted(p.name for p in ROOT.glob('*.py') if p.name in expected['python_sha256'])
    assert len(actual_names)==len(expected['python_sha256'])==67
    for name,hash_value in expected['python_sha256'].items():
        assert sha256(ROOT/name)==hash_value,(name,'source changed')
    assert sha256(ROOT/'genesis_kernel.py')==EXPECTED_KERNEL
    return {'inherited_python_unchanged':len(expected['python_sha256']),
            'kernel_sha256':EXPECTED_KERNEL}


def verify_manifest():
    manifest=json.loads((ROOT/'g021_manifest.json').read_text())
    seen=set(manifest['files'])
    paths={str(p.relative_to(ROOT)) for p in ROOT.rglob('*') if p.is_file()
           and '__pycache__' not in p.parts and p.name!='g021_manifest.json'}
    assert seen==paths, {'missing':sorted(paths-seen),'unexpected':sorted(seen-paths)}
    for name,sha in manifest['files'].items():
        assert sha256(ROOT/name)==sha,('bad package hash',name)
    return {'checked_files':len(manifest['files'])}


def verify_report():
    from g021_cascades import experiment
    actual=experiment()
    saved=json.loads((ROOT/'g021_report.json').read_text())
    assert actual==saved
    assert len(actual['constructed'])==28
    assert sum(x['passed'] for x in actual['relabels'])==256
    assert actual['scheduler_trials']=={'total':48,'passed':48}
    return {'constructed_worlds':28,'id_relabel_checks':256,'scheduler_checks':48}


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--full',action='store_true',help='Recompute all construction and relabel checks')
    parser.add_argument('--manifest',action='store_true',help='Verify packaged file SHA256 hashes')
    args=parser.parse_args()
    result={'archive':verify_archive(),'source':verify_source()}
    if args.full:result['experiment_recomputed']=verify_report()
    if args.manifest:result['manifest']=verify_manifest()
    print(json.dumps(result,sort_keys=True,indent=2))


if __name__=='__main__':main()
