"""Hash-chained independent step replay for Genesis G-014 witnesses."""
from __future__ import annotations
import argparse
import json
import sqlite3
from pathlib import Path
from genesis_kernel import canonical, digest
from g014_continuity import CycleWorld


def create(dbpath, witness_path):
    if Path(dbpath).exists():
        raise FileExistsError(dbpath)
    record = json.loads(Path(witness_path).read_text())
    db = sqlite3.connect(dbpath)
    try:
        db.execute('CREATE TABLE events(seq INTEGER PRIMARY KEY, payload TEXT NOT NULL, '
                   'prior TEXT NOT NULL, checksum TEXT NOT NULL)')
        db.execute('CREATE TABLE final(state TEXT NOT NULL)')
        sequence = [{'initialize': record['initial_state']}]
        sequence.extend({'step': ev} for ev in record['events'])
        predecessor = 'ROOT'
        for step, payload in enumerate(sequence):
            ch = digest({'prior': predecessor, 'payload': payload})
            db.execute('INSERT INTO events VALUES (?,?,?,?)',
                       (step, canonical(payload), predecessor, ch))
            predecessor = ch
        db.execute('INSERT INTO final VALUES (?)', (canonical(record['final_state']),))
        db.commit()
    finally:
        db.close()
    return verify(dbpath)


def verify(dbpath):
    db = sqlite3.connect(dbpath)
    try:
        rows = db.execute('SELECT seq,payload,prior,checksum FROM events ORDER BY seq').fetchall()
        latest = db.execute('SELECT state FROM final').fetchone()
    finally:
        db.close()
    if not rows or not latest:
        raise AssertionError('Incomplete event journal')
    predecessor = 'ROOT'
    world = None
    for idx, (seq, payload_str, prior, check) in enumerate(rows):
        data = json.loads(payload_str)
        if seq != idx or predecessor != prior or digest({'prior': prior, 'payload': data}) != check:
            raise AssertionError('Tampered or out-of-order event journal')
        if idx == 0:
            world = CycleWorld.restore(data['initialize'])
        elif world.advance() != data['step']:
            raise AssertionError('Transition did not replay')
        predecessor = check
    if canonical(world.state()) != latest[0]:
        raise AssertionError('Archived final state does not match replay')
    return {'verified': True, 'events': len(rows), 'epochs': world.ecology.cycles,
            'final_hash': digest(world.state()),
            'collected': world.collected, 'recycled_releases': world.recycled_releases}

if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('command', choices=('create','verify'))
    p.add_argument('--db', default='g014_world.sqlite')
    p.add_argument('--witness', default='g014_treatment_witness.json')
    a = p.parse_args()
    print(verify(a.db) if a.command == 'verify' else create(a.db, a.witness))
