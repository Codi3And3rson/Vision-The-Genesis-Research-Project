"""Native-law only relay archive using Genesis's original verified SQLite archive.

The externally prepared input is part of the initial condition. Every event
*after initialization* is a native six-rule rewrite checked by UniverseArchive.
"""
from __future__ import annotations
import argparse, json, sqlite3
from pathlib import Path
from genesis_kernel import UniverseArchive, digest, canonical
from g016_port import relay_base, token, SYMBOLS


def prepare(material=None, cut=None):
    w=relay_base(4)
    if cut is not None:
        a=(cut+1,1);b=(cut+2,0) if cut<3 else (5,1)
        if w.wires.get(a)!=b:raise AssertionError('Missing intended wire')
        del w.wires[a];del w.wires[b]
    if material is not None:
        n=w.new_agent(material);w.connect((1,0),(n,0))
    w.validate()
    return w


def create(db='g016_relay.sqlite',witness='g016_relay_witness.json'):
    db=Path(db);witness=Path(witness)
    if db.exists():db.unlink()
    rows={}
    cases=[(name,name,None) for name in SYMBOLS]+[('no_input',None,None)]+[(f'cut_{i}','epsilon',i) for i in range(4)]
    with UniverseArchive(db) as archive:
        for name,material,cut in cases:
            w=prepare(material,cut)
            before=token(w,(5,1));initial=digest(w.state())
            archive.initialize(name,w)
            while w.active_pairs():
                action=w.step(); archive.commit_step(name,w,action)
            evidence=archive.verify(name)
            rows[name]={'material':material,'cut':cut,'initial_hash':initial,
                        'initial_token':before,'final_token':token(w,(5,1)),
                        'final_hash':digest(w.state()),'rewrites':w.tick,
                        'archive':evidence}
    witness.write_text(json.dumps({'rows':rows,'conditions':'Inputs and wire cuts are initial conditions; post-init events are native rewrites only'},sort_keys=True,indent=2)+'\n')
    return verify(db,witness)


def verify(db='g016_relay.sqlite',witness='g016_relay_witness.json'):
    w=json.loads(Path(witness).read_text())
    rows=w['rows'];total=0
    with UniverseArchive(db) as archive:
        for name,record in rows.items():
            intended=prepare(record['material'],record['cut'])
            if digest(intended.state())!=record['initial_hash']:
                raise AssertionError('Unexpected initial condition')
            re=archive.verify(name)
            if re!=record['archive']:
                raise AssertionError('Replayed archive differs')
            replayed=archive.load(name)
            if (replayed.tick!=record['rewrites'] or
                digest(replayed.state())!=record['final_hash'] or
                token(replayed,(5,1))!=record['final_token']):
                raise AssertionError('Receiver outcome differs')
            total+=re['events']
    return {'verified':True,'worlds':len(rows),'journal_entries':total,
            'receiver_epsilon':rows['epsilon']['final_token'],
            'receiver_delta':rows['delta']['final_token'],
            'receiver_gamma':rows['gamma']['final_token']}

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('command',choices=['create','verify']);p.add_argument('--db',default='g016_relay.sqlite');p.add_argument('--witness',default='g016_relay_witness.json');a=p.parse_args()
    print(canonical(create(a.db,a.witness) if a.command=='create' else verify(a.db,a.witness)))
