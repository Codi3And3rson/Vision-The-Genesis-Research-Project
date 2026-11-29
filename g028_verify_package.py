"""Read-only integrity, founding-law, and G-028 archived-histories verifier."""
from __future__ import annotations
import argparse
import hashlib
import json
from pathlib import Path
from g028_handoff import verify_exhibit

HERE=Path(__file__).resolve().parent

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def verify():
    inventory=json.loads((HERE/'G028_FILE_MANIFEST.json').read_text())
    provenance=json.loads((HERE/'SOURCE_INTEGRITY_0_28.json').read_text())
    for item in inventory['files']:
        path=HERE/item['path']
        assert path.is_file() and path.stat().st_size==item['size'], item['path']
        assert sha(path)==item['sha256'],item['path']
    for item in provenance['inherited_python_files']:
        assert sha(HERE/item['path'])==item['sha256'],item['path']
    assert len(provenance['inherited_python_files'])==89
    for k,v in {'genesis_kernel.py':'67ae1afcbac32ca8d6422c95c331dfda5bba367cda8d6d4cfd2b85b9cec1ace2',
                'genesis_explorer.py':'fb63e7c3ba09278b194533b04f13e8c56ae4d2800261e865f740bea7a6e35749'}.items():
        assert sha(HERE/k)==v,k
    j=json.loads((HERE/'g028_results.json').read_text())
    replay=verify_exhibit(j['exhibit'])
    assert j['screen']['totals']['persist_packet_designs']==96264
    assert j['screen']['totals']['numeric_only_packet_designs']==6876
    assert not j['screen']['bounded_fixed_second_gate_handoff_found']
    assert j['screen']['single_spatial_dock_tested'] is False
    return {'verified':True,'files':len(inventory['files']),
            'inherited_python_files':len(provenance['inherited_python_files']),
            'native_rewrites_replayed':replay,'founding_laws_unchanged':True}

if __name__=='__main__':
    print(json.dumps(verify(),sort_keys=True))
