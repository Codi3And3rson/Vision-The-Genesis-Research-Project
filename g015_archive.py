"""G-015 independent SQLite hash-linked replay plus observed event witnesses.

The journal contains supplies, encounters and original native rewrites. The
observer's output events are independently reconstructed from the same initial
world and real transitions: they are never injected as physical actions.
"""
from __future__ import annotations
import argparse,json
from pathlib import Path
from genesis_bridge import BridgeWorld,BridgeArchive,seed_141,OUTPUT
from genesis_kernel import canonical,digest
from g015_live import pulse,one_round


def make(dbpath, witness_path, *, damage=1,seed=1):
    if Path(dbpath).exists() or Path(witness_path).exists():
        raise FileExistsError('Research artifact already exists')
    worlds={
        'live':(True,['gamma','delta','gamma','delta'],True),
        'alternate':(True,['delta'],True),
        'no_material':(True,['gamma'],False),
        'no_contact':(False,['gamma'],True),
    }
    summary={'damage':damage,'seed':seed,'worlds':{}}
    with BridgeArchive(dbpath) as archive:
        for name,(contact,sequence,supply) in worlds.items():
            world=BridgeWorld.setup(seed_141(),damage,seed,contact=contact)
            archive.initialize(name,world)
            records=[]
            for material in sequence:
                initial=world.state()
                computed=pulse(initial,material,supply=supply,contact=contact,trace=True)
                for ev in computed['trace']:
                    if archive.apply(world,ev)!=ev:
                        raise AssertionError('Event failed to replay while archiving')
                    archive.commit(name,world,ev)
                if world.state()!=computed['state']:
                    raise AssertionError('Archived state is not the continuous world')
                records.append({'input':material if supply else None,
                    'before_hash':digest(initial),
                    'after_hash':digest(world.state()),
                    'output_events':computed['output_events'],
                    'output_signature':computed['output_signature'],
                    'derived_events':computed['derived_events'],
                    'sensor_initial_hash':digest(computed['sensor_initial']),
                    'sensor_final_hash':digest(computed['sensor_final']),
                    'contacts':computed['contacts'],'rewrites':computed['rewrites']})
            summary['worlds'][name]={'initial_state':BridgeWorld.setup(seed_141(),damage,seed,contact=contact).state(),
                'contact':contact,'supply':supply,'rounds':records,
                'archive':archive.verify(name)}
    Path(witness_path).write_text(json.dumps(summary,sort_keys=True,indent=2)+'\n')
    return verify(dbpath,witness_path)


def verify(dbpath,witness_path):
    report=json.loads(Path(witness_path).read_text())
    with BridgeArchive(dbpath) as archive:
        for name, info in report['worlds'].items():
            if archive.verify(name)!=info['archive']:
                raise AssertionError('Archived hash chain differs')
            current=info['initial_state']
            for rd in info['rounds']:
                observed=pulse(current,rd['input'] or 'gamma',supply=info['supply'],contact=info['contact'])
                recomputed={'input':rd['input'],
                    'before_hash':digest(current),
                    'after_hash':digest(observed['state']),
                    'output_events':observed['output_events'],
                    'output_signature':observed['output_signature'],
                    'derived_events':observed['derived_events'],
                    'sensor_initial_hash':digest(observed['sensor_initial']),
                    'sensor_final_hash':digest(observed['sensor_final']),
                    'contacts':observed['contacts'],'rewrites':observed['rewrites']}
                if rd!=recomputed:raise AssertionError('Reported live signals differ from independent replay')
                current=observed['state']
            if digest(current)!=info['archive']['final_hash']:
                raise AssertionError('Output witness state is inconsistent')
    d=report['damage'];s=report['seed']
    live=BridgeWorld.setup(seed_141(),d,s).state()
    checks=[]
    for idx,symbol in enumerate(['gamma','delta','gamma','delta']):
        row=one_round(live,live_input=symbol)
        checks.append(row['causal'] and row['differential'] and row['responses'][symbol]['anchor_survives'])
        live=row['live_state']
    if digest(live)!=report['worlds']['live']['archive']['final_hash']:
        raise AssertionError('Witness violates live-state continuation')
    return {'verified':True,'worlds':len(report['worlds']),
            'live_rounds':len(report['worlds']['live']['rounds']),
            'causal_rounds':checks,
            'archived_events':sum(info['archive']['events'] for info in report['worlds'].values())}

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('command',choices=['make','verify']);p.add_argument('--db',default='g015_world.sqlite');p.add_argument('--witness',default='g015_witness.json');p.add_argument('--damage',type=int,default=1);p.add_argument('--seed',type=int,default=1)
    a=p.parse_args()
    result=make(a.db,a.witness,damage=a.damage,seed=a.seed) if a.command=='make' else verify(a.db,a.witness)
    print(canonical(result))
