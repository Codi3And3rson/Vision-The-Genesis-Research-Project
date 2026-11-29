"""G-013 replayable SQLite journal for a finite-reservoir witness."""
import json
import sqlite3
from pathlib import Path
from genesis_kernel import digest, canonical
from g013_flux import FluxWorld


def create(dbname, evidence):
    if Path(dbname).exists():raise FileExistsError(dbname)
    data=json.loads(Path(evidence).read_text())
    with sqlite3.connect(dbname) as db:
        db.execute('CREATE TABLE events(seq INTEGER PRIMARY KEY, payload TEXT NOT NULL, predecessor TEXT NOT NULL, checksum TEXT NOT NULL)')
        start={'initial':data['initial_state']};last='ROOT'
        for seq,ev in enumerate([start]+[{'step':e} for e in data['events']]):
            checksum=digest({'prior':last,'event':ev})
            db.execute('INSERT INTO events VALUES(?,?,?,?)',(seq,canonical(ev),last,checksum));last=checksum
        db.execute('CREATE TABLE final(state TEXT NOT NULL)')
        db.execute('INSERT INTO final VALUES(?)',(canonical(data['final_state']),))
    return verify(dbname)


def verify(dbname):
    with sqlite3.connect(dbname) as db:
        rows=db.execute('SELECT seq,payload,predecessor,checksum FROM events ORDER BY seq').fetchall()
        target=db.execute('SELECT state FROM final').fetchone()
    if not rows or target is None:raise AssertionError('Missing events/final state')
    prev='ROOT';world=None
    for i,(seq,raw,prior,checksum) in enumerate(rows):
        ev=json.loads(raw)
        if i!=seq or prior!=prev or digest({'prior':prior,'event':ev})!=checksum:
            raise AssertionError('Journal chain broken')
        if i==0:
            world=FluxWorld.restore(ev['initial'])
        elif world.advance()!=ev['step']:
            raise AssertionError('Unlawful event')
        prev=checksum
    if canonical(world.state())!=target[0]:raise AssertionError('Final state disagrees')
    return {'verified':True,'events':len(rows),'epochs':world.world.cycles,
            'final_hash':digest(world.state()),'released':world.births}

if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser();p.add_argument('command',choices=('create','verify'))
    p.add_argument('--db',default='g013_world.sqlite');p.add_argument('--witness',default='g013_witness.json')
    a=p.parse_args();print(verify(a.db) if a.command=='verify' else create(a.db,a.witness))
