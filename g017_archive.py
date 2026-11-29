"""G-017 event-hash-linked SQLite ledger with fully recomputed transition replay.

Input attachments are marked EXTERNAL. Only original six native rules implement
subsequent rewrites. No event may fabricate an output, clone a graph, detach a
wire, or reset the source or receiver.
"""
from __future__ import annotations
import argparse, json, sqlite3
from pathlib import Path
from genesis_kernel import Universe, canonical, digest
from g017_channel import RECEIVER, run_protocol, select_source, token, _relay_with_budget
from g017_screen import candidate

CASES={
    'delta_16':{'pulses':16,'material':'delta','capacity':512,'fuel':1000},
    'delta_32':{'pulses':32,'material':'delta','capacity':512,'fuel':1000},
    'epsilon':{'pulses':3,'material':'epsilon','capacity':512,'fuel':1000},
    'gamma':{'pulses':6,'material':'gamma','capacity':512,'fuel':1000},
    'candidate_63':{'pulses':3,'material':'delta','capacity':128,'fuel':200,'candidate_index':63},
    'candidate_2391':{'pulses':3,'material':'delta','capacity':128,'fuel':200,'candidate_index':2391},
}

def invoke(params, trace=False):
    options={k:v for k,v in params.items() if k!='candidate_index'}
    if 'candidate_index' in params:
        item=candidate(params['candidate_index'])
        if item is None:raise AssertionError('Missing expected candidate')
        u,receiver=item
        return run_protocol(**options,initial=u.state(),receiver=receiver,trace=trace)
    return run_protocol(**options,trace=trace)

def receiver_for(params):
    if 'candidate_index' in params:
        return candidate(params['candidate_index'])[1]
    return RECEIVER



def event_hash(prev,sh,payload):
    return digest({'previous':prev,'state_hash':sh,'event':payload})


def connect(path):
    db=sqlite3.connect(str(path))
    db.executescript('''CREATE TABLE IF NOT EXISTS worlds(
       name TEXT PRIMARY KEY,params_json TEXT NOT NULL,initial_json TEXT NOT NULL,
       final_hash TEXT NOT NULL,summary_json TEXT NOT NULL);
       CREATE TABLE IF NOT EXISTS events(
       name TEXT NOT NULL,seq INTEGER NOT NULL,payload_json TEXT NOT NULL,
       state_hash TEXT NOT NULL,previous_hash TEXT NOT NULL,event_hash TEXT NOT NULL,
       PRIMARY KEY(name,seq), FOREIGN KEY(name) REFERENCES worlds(name));''')
    return db


def create(db_path='g017_worlds.sqlite',witness_path='g017_witness.json'):
    db_path=Path(db_path);witness_path=Path(witness_path)
    if db_path.exists():db_path.unlink()
    rows={}
    with connect(db_path) as db:
        for name,params in CASES.items():
            result=invoke(params,trace=True)
            world=result['initial_state'];initial=digest(world)
            db.execute('INSERT INTO worlds VALUES (?,?,?,?,?)',
                       (name,canonical(params),canonical(world),result['summary']['final_state_hash'],
                        canonical(result['summary'])))
            event={'kind':'initialize','initial_state':world}
            previous='GENESIS';sh=initial;chain=event_hash(previous,sh,event)
            db.execute('INSERT INTO events VALUES (?,?,?,?,?,?)',
                       (name,0,canonical(event),sh,previous,chain))
            previous=chain
            for seq,payload in enumerate(result['events'],1):
                sh=payload['state_hash'];chain=event_hash(previous,sh,payload)
                db.execute('INSERT INTO events VALUES (?,?,?,?,?,?)',
                           (name,seq,canonical(payload),sh,previous,chain))
                previous=chain
            rows[name]={'parameters':params,'initial_hash':initial,
                        'final_hash':result['summary']['final_state_hash'],
                        'summary':result['summary'],'events':len(result['events'])+1,
                        'event_chain_head':previous}
    witness_path.write_text(json.dumps({'protocol':'g017-state-replay-v1','worlds':rows},sort_keys=True,indent=2)+'\n')
    return verify(db_path,witness_path)


def verify(db_path='g017_worlds.sqlite',witness_path='g017_witness.json'):
    evidence=json.loads(Path(witness_path).read_text())
    if evidence['protocol']!='g017-state-replay-v1':raise AssertionError('Bad witness format')
    event_totals=0;native=0;externals=0
    with connect(db_path) as db:
        names=[r[0] for r in db.execute('SELECT name FROM worlds ORDER BY name')]
        if names!=sorted(CASES):raise AssertionError('Unexpected archived world set')
        for name in names:
            row=db.execute('SELECT params_json,initial_json,final_hash,summary_json FROM worlds WHERE name=?',(name,)).fetchone()
            params,initial,final_hash,saved_summary=json.loads(row[0]),json.loads(row[1]),row[2],json.loads(row[3])
            if params!=CASES[name] or digest(initial)!=evidence['worlds'][name]['initial_hash']:
                raise AssertionError('World metadata mismatch')
            u=Universe.from_state(initial)
            check=invoke({**params,'pulses':0},trace=True)
            if u.state()!=check['initial_state']:
                raise AssertionError('Initial world not reproducible from declared generator')
            receiver=receiver_for(params)
            entries=db.execute('SELECT seq,payload_json,state_hash,previous_hash,event_hash FROM events WHERE name=? ORDER BY seq',(name,)).fetchall()
            if not entries:raise AssertionError('No events')
            previous='GENESIS'
            for expected_index,(seq,payload_js,sh,prev,eh) in enumerate(entries):
                if seq!=expected_index or prev!=previous:raise AssertionError('Broken chain linkage')
                payload=json.loads(payload_js)
                if seq==0:
                    if payload!={'kind':'initialize','initial_state':initial}:
                        raise AssertionError('Tampered genesis event')
                elif payload['kind']=='external_input':
                    selected=select_source(u,receiver)
                    if selected is None or selected[0]!=payload['source'] or payload['symbol']!=params['material']:
                        raise AssertionError('Unlawful or targeted external injection')
                    n=u.new_agent(payload['symbol'])
                    if n!=payload['new_node']:raise AssertionError('Falsified injected node ID')
                    u.connect((selected[0],0),(n,0))
                    u.validate();externals+=1
                elif payload['kind']=='native_rewrite':
                    pair=tuple(payload['pair'])
                    pairs=u.active_pairs()
                    if not pairs or tuple(pairs[0])!=pair:
                        raise AssertionError('Non-min-scheduler rewrite')
                    before=set(u.agents);rule=u.rewrite(*pair)
                    if rule!=payload['rule'] or sorted(set(u.agents)-before)!=payload['new_nodes']:
                        raise AssertionError('Rule/offspring mismatch')
                    native+=1
                elif payload['kind']=='end_round':
                    if payload['receiver_token']!=token(u,receiver):
                        raise AssertionError('False receiver token')
                else:raise AssertionError('Unrecognized event')
                if digest(u.state())!=sh or payload.get('state_hash',sh)!=sh:
                    raise AssertionError('Replayed state disagrees')
                if event_hash(previous,sh,payload)!=eh:raise AssertionError('Broken event hash')
                previous=eh
            if len(entries)!=evidence['worlds'][name]['events'] or previous!=evidence['worlds'][name]['event_chain_head']:
                raise AssertionError('Event count/head mismatch')
            if digest(u.state())!=final_hash or final_hash!=evidence['worlds'][name]['final_hash']:
                raise AssertionError('Final-state mismatch')
            fresh=invoke(params)['summary']
            if saved_summary!=fresh or evidence['worlds'][name]['summary']!=fresh:
                raise AssertionError('Summary does not recompute')
            event_totals+=len(entries)
    return {'verified':True,'worlds':len(names),'events':event_totals,
            'native_rewrites':native,'external_inputs':externals}

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('command',choices=('create','verify'))
    ap.add_argument('--db',default='g017_worlds.sqlite');ap.add_argument('--witness',default='g017_witness.json');a=ap.parse_args()
    print(canonical(create(a.db,a.witness) if a.command=='create' else verify(a.db,a.witness)))
