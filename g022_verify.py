"""Independent G-022 verifier: reconstruct worlds and apply original native laws.

Replay intentionally does not call g022_packets.replay or inject. The only
world-writing instructions in replay are creation of each recorded external
packet and Universe.rewrite on the explicitly recorded principal-principal pair.
"""
from __future__ import annotations
import argparse
import hashlib
import json
from pathlib import Path
from genesis_kernel import Universe,digest
from g016_port import token
from g019_invariants import port_class

ROOT=Path(__file__).resolve().parent
EXPECTED_KERNEL='67ae1afcbac32ca8d6422c95c331dfda5bba367cda8d6d4cfd2b85b9cec1ace2'

def checksum(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def verify_history(h):
    w=Universe.from_state(h['initial_state'])
    receiver=h['receiver']
    assert not w.active_pairs()
    prev=digest({'g022':'initial','state_hash':digest(w.state())})
    counts={'external_packet':0,'native_rewrite':0}
    current_round=0;rewrites_in_round=0;before=None
    for event in h['events']:
        assert prev==event['previous_event_hash']
        payload={k:v for k,v in event.items() if k not in ('previous_event_hash','event_hash')}
        assert event['event_hash']==digest({'previous_event_hash':prev,'payload':payload})
        if event['kind']=='external_packet':
            if current_round:
                assert rewrites_in_round==2
                assert token(w,(receiver,1))==h['rows'][current_round-1]['after']
                assert port_class(w,receiver,1)=='mutable_auxiliary'
            assert not w.active_pairs()
            current_round+=1
            assert current_round==event['round']
            assert event['gate']==h['gates'][current_round-1]
            assert event['symbol']==h['packet_symbols'][current_round-1]
            assert event['loop'] is True
            before=token(w,(receiver,1))
            assert before==h['rows'][current_round-1]['before']
            packet=w.new_agent(event['symbol'])
            assert packet==event['node']
            w.connect((packet,1),(packet,2))
            w.connect((packet,0),(event['gate'],0))
            assert token(w,(receiver,1))==before
            rewrites_in_round=0
        elif event['kind']=='native_rewrite':
            assert current_round==event['round'] and rewrites_in_round<2
            a,b=event['pair']
            assert w.wires.get((a,0))==(b,0)
            assert w.rewrite(a,b)==event['rule']
            rewrites_in_round+=1
            if rewrites_in_round==2:
                row=h['rows'][current_round-1]
                assert token(w,(receiver,1))==row['after']
                assert token(w,(receiver,1))!=before
                assert port_class(w,receiver,1)=='mutable_auxiliary'
                assert not w.active_pairs()
        else:raise AssertionError('Unknown event kind')
        counts[event['kind']]+=1
        assert event['state_hash']==digest(w.state())
        prev=event['event_hash']
    assert current_round==h['rounds'] and rewrites_in_round==2
    assert counts=={'external_packet':h['rounds'],'native_rewrite':2*h['rounds']}
    assert prev==h['last_event_hash']
    assert w.state()==h['final_state'] and digest(w.state())==h['final_hash']
    assert port_class(w,receiver,1)=='mutable_auxiliary'
    return {'verified':True,'external_packets':counts['external_packet'],
            'native_rewrites':counts['native_rewrite'],
            'events':len(h['events']),'final_hash':digest(w.state())}

def verify_archive():
    content=json.loads((ROOT/'g022_archive.json').read_text())
    assert content['experiment']=='G-022'
    assert len(content['histories'])==4
    return [verify_history(h) for h in content['histories']]

def verify_source():
    obj=json.loads((ROOT/'SOURCE_INTEGRITY_0_21.txt').read_text())
    expected=obj['python_sha256']
    assert obj['base']=='genesis_seed_0_21'
    for name,hash_value in expected.items():
        assert (ROOT/name).is_file() and checksum(ROOT/name)==hash_value,('inherited source modified',name)
    assert checksum(ROOT/'genesis_kernel.py')==EXPECTED_KERNEL
    assert len(expected)==70
    return {'python_modules_unchanged':len(expected),'original_kernel_sha256':EXPECTED_KERNEL}

def verify_report():
    from g022_packets import experiment
    actual=experiment()
    expected=json.loads((ROOT/'g022_report.json').read_text())
    assert actual==expected
    assert len(actual['constructed'])==24
    assert all(x['receiver_changes']==x['stages'] and x['remaining_mutable'] for x in actual['constructed'])
    assert sum(r['passed'] for r in actual['relabel'])==256
    assert actual['scheduling']=={'attempted':48,'passed':48}
    assert sum(len(x['controls']) for x in actual['counterfactuals'])==14
    return {'constructed':24,'counterfactual_rounds':14,'relabels':256,'scheduling':48}

def verify_manifest():
    hashes=json.loads((ROOT/'g022_manifest.json').read_text())['files']
    actual={str(p.relative_to(ROOT)) for p in ROOT.rglob('*') if p.is_file()
            and '__pycache__' not in p.parts and p.name!='g022_manifest.json'}
    assert set(hashes)==actual,(sorted(set(hashes)-actual),sorted(actual-set(hashes)))
    for name,h in hashes.items():
        assert checksum(ROOT/name)==h,('file integrity',name)
    return {'files_checked':len(hashes)}

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--full',action='store_true')
    ap.add_argument('--manifest',action='store_true')
    args=ap.parse_args()
    data={'archive':verify_archive(),'source':verify_source()}
    if args.full:data['report']=verify_report()
    if args.manifest:data['manifest']=verify_manifest()
    print(json.dumps(data,indent=2,sort_keys=True))

if __name__=='__main__':main()
