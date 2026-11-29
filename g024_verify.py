"""Independent G-024 verification of replay, reports, and inherited law integrity."""
from __future__ import annotations
import argparse
import hashlib
import json
from pathlib import Path
from genesis_kernel import Universe,digest
from g016_port import token
from g019_invariants import port_class

ROOT=Path(__file__).resolve().parent
EXPECTED_KERNEL_SHA='67ae1afcbac32ca8d6422c95c331dfda5bba367cda8d6d4cfd2b85b9cec1ace2'
DOCK=(0,0)


def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def locations(places):return [[n,list(v)] for n,v in sorted(places.items())]


def replay(history):
    world=Universe.from_state(history['initial_state'])
    pos={int(n):tuple(cell) for n,cell in history['initial_locations']}
    assert digest(world.state())==history['initial_hash']
    prior=digest({'g024':'initial','world':digest(world.state()),
                  'locations':digest(locations(pos))})
    counts={'native_rewrite':0,'external_spatial_packet':0}
    per_round={}
    receiver=history['receiver']
    for event in history['events']:
        payload={k:v for k,v in event.items() if k not in ('previous_event_hash','event_hash')}
        assert event['previous_event_hash']==prior
        assert event['event_hash']==digest({'previous_event_hash':prior,'payload':payload})
        round_i=event['round'];per_round.setdefault(round_i,[])
        if event['kind']=='external_spatial_packet':
            assert not world.active_pairs()
            options=[n for n,cell in pos.items() if cell==DOCK
                     and n in world.agents and (n,0) not in world.wires]
            assert len(options)==1 and options[0]==event['gate']
            assert event['position']==list(DOCK) and event['loop']
            assert event['symbol'] in ('gamma','delta')
            assert event['symbol']==history['word'][round_i-1]
            assert token(world,(receiver,1))==history['rows'][round_i-1]['before']
            inp=world.new_agent(event['symbol'])
            assert inp==event['packet']
            pos[inp]=DOCK
            world.connect((inp,1),(inp,2))
            world.connect((inp,0),(options[0],0))
            assert token(world,(receiver,1))==history['rows'][round_i-1]['before']
        elif event['kind']=='native_rewrite':
            a,b=event['pair']
            assert sorted([a,b]) in [list(p) for p in world.active_pairs()]
            before=set(world.agents)
            loc=pos[a] if pos[a]==pos[b] else (1,0)
            assert event['rule']==world.rewrite(a,b)
            after=set(world.agents)
            for n in before-after:pos.pop(n)
            for n in after-before:pos[n]=loc
            per_round[round_i].append(event['rule'])
        else:raise AssertionError('Unknown event kind')
        counts[event['kind']]+=1
        assert event['world_hash']==digest(world.state())
        assert event['locations_hash']==digest(locations(pos))
        prior=event['event_hash']
    assert counts['external_spatial_packet']==history['external_packets']==history['processed']
    assert counts['native_rewrite']==history['native_rewrites']
    assert prior==history['last_event_hash']
    assert world.state()==history['final_state']
    assert digest(world.state())==history['final_hash']
    assert locations(pos)==history['final_locations']
    assert digest(locations(pos))==history['final_locations_hash']
    assert all(per_round[row['round']]==row['native_rules'] for row in history['rows'])
    if history['rows']:
        assert token(world,(receiver,1))==history['rows'][-1]['after']
        assert (port_class(world,receiver,1)=='mutable_auxiliary')==history['receiver_mutable']
    return {'verified':True,'events':len(history['events']),
            'native_rewrites':counts['native_rewrite'],
            'external_contacts':counts['external_spatial_packet'],
            'final_hash':history['final_hash']}


def verify_archive():
    evidence=json.loads((ROOT/'g024_archive.json').read_text())
    assert evidence['experiment']=='G-024' and len(evidence['histories'])==4
    return [{'name':one['name'],**replay(one['result'])} for one in evidence['histories']]


def verify_report():
    from g024_renewal import experiment
    actual=experiment()
    saved=json.loads((ROOT/'g024_report.json').read_text())
    assert saved==json.loads(json.dumps(actual)), 'Numerical output differs'
    assert len(actual['scale'])==24
    assert all(x['completed'] and x['responses']==x['stages']
               and x['rewrites']==3*x['stages']-1 for x in actual['scale'])
    assert actual['exhaustive_sequences']['attempts']==512
    assert actual['exhaustive_sequences']['successes']==4
    assert sum(x['passed'] for x in actual['relabels'])==256
    assert actual['schedulers']['passed']==48
    assert all(not x['next_gate_exposed'] for x in actual['cuts'][:2])
    assert actual['fixed_node']['both_consumed']
    return {'recomputed':True,'scale_variants':24,'binary_trials':512,
            'binary_successes':4,'node_relabel_checks':256,
            'scheduler_checks':48,'cuts':len(actual['cuts'])}


def verify_source():
    old=ROOT/'SOURCE_INTEGRITY_0_23.json'
    manifest=json.loads(old.read_text())
    for file,h in manifest['python_sha256'].items():
        assert sha(ROOT/file)==h,('Inherited source mismatch',file)
    assert sha(ROOT/'genesis_kernel.py')==EXPECTED_KERNEL_SHA
    return {'inherited_python_modules_unchanged':len(manifest['python_sha256']),
            'kernel_sha256':EXPECTED_KERNEL_SHA}


def verify_manifest():
    spec=json.loads((ROOT/'G024_FILE_MANIFEST.json').read_text())
    for file,h in spec['sha256'].items():
        assert sha(ROOT/file)==h,('File integrity mismatch',file)
    return {'files_verified':len(spec['sha256'])}


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--full',action='store_true');ap.add_argument('--manifest',action='store_true')
    args=ap.parse_args()
    result={'source':verify_source(),'archive':verify_archive()}
    if args.full:result['report']=verify_report()
    if args.manifest:result['manifest']=verify_manifest()
    print(json.dumps(result,indent=2,sort_keys=True))

if __name__=='__main__':main()
