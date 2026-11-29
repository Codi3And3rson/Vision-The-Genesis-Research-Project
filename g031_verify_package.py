"""Read-only verification of Genesis Seed 0.31 package and archived native laws."""
from __future__ import annotations
import hashlib
import json
from pathlib import Path
from g031_convergence import replay_arm

ROOT=Path(__file__).resolve().parent

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def verify():
    inventory=json.loads((ROOT/'G031_FILE_MANIFEST.json').read_text())
    inherited=json.loads((ROOT/'SOURCE_INTEGRITY_0_31.json').read_text())
    assert len(inherited['inherited_python_files'])==98
    for f in inherited['inherited_python_files']:
        assert sha(ROOT/f['path'])==f['sha256'],f['path']
    for f in inventory['files']:
        path=ROOT/f['path']
        assert path.is_file() and path.stat().st_size==f['size'],f['path']
        assert sha(path)==f['sha256'],f['path']
    assert sha(ROOT/'genesis_kernel.py')=='67ae1afcbac32ca8d6422c95c331dfda5bba367cda8d6d4cfd2b85b9cec1ace2'
    assert sha(ROOT/'genesis_explorer.py')=='fb63e7c3ba09278b194533b04f13e8c56ae4d2800261e865f740bea7a6e35749'
    d=json.loads((ROOT/'g031_results.json').read_text())
    archive=[x for branch in d['causal_witness']['arms'].values() for x in branch.values()]
    archive.extend(x for branch in d['two_port_common_release']['arms'].values()
                   for label,x in branch.items() if label!='port1_readout')
    archive.append(d['two_port_common_release']['no_contact'])
    replays=sum(replay_arm(x) for x in archive)
    assert replays==d['archived_native_rewrites']
    assert d['primary_objective_met'] is False
    assert d['expanded_survey']['counts'].get('both_release_and_binary_decode',0)==0
    assert d['two_port_common_release']['causal_postdecode_release'] is False
    return {'verified':True,'files_checked':len(inventory['files']),
            'inherited_python_files_unchanged':len(inherited['inherited_python_files']),
            'causal_histories':len(archive),
            'native_rewrites_replayed':replays,'external_host_ablations':d['archived_host_ablations'],
            'primary_objective_met':False}

if __name__=='__main__':print(json.dumps(verify(),sort_keys=True))
