"""Independent G-023 audit. Native replay uses only Universe.rewrite.

The input handler follows local receiver wires directly. It does not invoke
G-023 run/resolve_socket or any G-022 injection/routing functions during replay.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

from genesis_kernel import Universe, digest
from g016_port import token
from g019_invariants import port_class

ROOT=Path(__file__).resolve().parent
EXPECTED_KERNEL='67ae1afcbac32ca8d6422c95c331dfda5bba367cda8d6d4cfd2b85b9cec1ace2'


def sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def native_socket(u,receiver):
    """Independently resolved strictly local receiver-relative gateway."""
    neighbor=u.wires.get((receiver,1))
    if neighbor is None or neighbor[1]!=1:return None
    head=u.wires.get((neighbor[0],0))
    if head is None or head[1]!=1:return None
    g=head[0]
    if g not in u.agents or (g,0) in u.wires:return None
    return g


def replay_one(data):
    w=Universe.from_state(data['initial_state']);receiver=data['receiver']
    assert digest(w.state())==data['initial_hash']
    prev=digest({'g023':'initial','state_hash':digest(w.state())})
    rewrites=attachments=0
    round_i=0
    before=None
    for e in data['events']:
        assert prev==e['previous_event_hash'], ('broken prev',round_i)
        payload={k:v for k,v in e.items() if k not in ('event_hash','previous_event_hash')}
        assert e['event_hash']==digest({'previous_event_hash':prev,'payload':payload})
        if e['kind']=='external_packet':
            if round_i:
                assert not w.active_pairs()
                assert token(w,(receiver,1))==data['rows'][round_i-1]['after']
            assert e['round']==round_i+1
            assert native_socket(w,receiver)==e['gate'], ('wrong_gate',round_i)
            assert (e['gate'],0) not in w.wires
            assert e['symbol'] in ('gamma','delta') and e['loop'] is True
            before=token(w,(receiver,1))
            assert before==data['rows'][round_i]['before']
            p=w.new_agent(e['symbol']);assert p==e['packet']
            w.connect((p,1),(p,2));w.connect((p,0),(e['gate'],0))
            assert token(w,(receiver,1))==before
            round_i+=1;attachments+=1
        elif e['kind']=='native_rewrite':
            assert e['round']==round_i
            a,b=e['pair'];assert w.wires.get((a,0))==(b,0)
            assert e['rule']==w.rewrite(a,b)
            rewrites+=1
        else:raise AssertionError('Unexpected event')
        assert digest(w.state())==e['state_hash']
        prev=e['event_hash']
    assert round_i==data['processed']==attachments
    assert rewrites==data['rewrites']
    assert prev==data['last_event_hash']
    assert data['final_state']==w.state() and digest(w.state())==data['final_hash']
    if data['rows']:
        assert token(w,(receiver,1))==data['rows'][-1]['after']
        assert data['rows'][-1]['receiver_mutable']==(port_class(w,receiver,1)=='mutable_auxiliary')
    return {'verified':True,'rounds':round_i,'native_rewrites':rewrites,
            'external_attachments':attachments,'events':len(data['events']),
            'final_hash':digest(w.state())}


def verify_archive():
    data=json.loads((ROOT/'g023_archive.json').read_text())
    assert data['experiment']=='G-023' and len(data['worlds'])==4
    return [{'name':entry['name'],**replay_one(entry['result'])} for entry in data['worlds']]


def verify_source():
    obj=json.loads((ROOT/'SOURCE_INTEGRITY_0_22.json').read_text())
    expected=obj['python_sha256']
    for name,h in expected.items():
        assert sha(ROOT/name)==h, ('Inherited Python modified',name)
    assert sha(ROOT/'genesis_kernel.py')==EXPECTED_KERNEL
    return {'inherited_python_modules_unchanged':len(expected),'kernel_sha256':EXPECTED_KERNEL}


def verify_report():
    from g023_interface import experiment
    report=json.loads((ROOT/'g023_report.json').read_text())
    actual=experiment()
    assert json.loads(json.dumps(actual))==report, 'Recomputed numerical report differs'
    assert len(actual['addressed_comparisons'])==16
    exhaustive=actual['exhaustive_binary_words']
    assert exhaustive['attempts']==512 and exhaustive['success_count']==4
    assert exhaustive['halt_reasons'].get('receiver_absorbed_or_lost')==508
    assert sum(row['passed'] for row in actual['relabels'])==256
    assert actual['schedulers']['passed']==96
    return {'recomputed':True,'binary_sequences':512,'successful':4,
            'addressed_comparisons':16,'relabel_checks':256,'schedule_checks':96}


def verify_files():
    obj=json.loads((ROOT/'G023_FILE_MANIFEST.json').read_text())
    for name,h in obj['sha256'].items():
        assert sha(ROOT/name)==h,('Packaged checksum mismatch',name)
    return {'verified':True,'files':len(obj['sha256'])}


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--full',action='store_true')
    ap.add_argument('--manifest',action='store_true')
    a=ap.parse_args()
    result={'source':verify_source(),'archive':verify_archive()}
    if a.full:result['report']=verify_report()
    if a.manifest:result['manifest']=verify_files()
    print(json.dumps(result,indent=2,sort_keys=True))

if __name__=='__main__':main()
