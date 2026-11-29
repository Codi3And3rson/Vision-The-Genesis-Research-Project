"""Seed 0.30 read-only checksum, inherited source, and native history verifier."""
from __future__ import annotations
import hashlib,json
from pathlib import Path
from g030_coupling import replay_arm

ROOT=Path(__file__).resolve().parent

def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()

def verify():
    manifest=json.loads((ROOT/'G030_FILE_MANIFEST.json').read_text())
    original=json.loads((ROOT/'SOURCE_INTEGRITY_0_30.json').read_text())
    for x in manifest['files']:
        f=ROOT/x['path']
        assert f.is_file() and f.stat().st_size==x['size'],x['path']
        assert sha(f)==x['sha256'],x['path']
    assert len(original['inherited_python_files'])==95
    for x in original['inherited_python_files']:
        assert sha(ROOT/x['path'])==x['sha256'],x['path']
    assert sha(ROOT/'genesis_kernel.py')=='67ae1afcbac32ca8d6422c95c331dfda5bba367cda8d6d4cfd2b85b9cec1ace2'
    assert sha(ROOT/'genesis_explorer.py')=='fb63e7c3ba09278b194533b04f13e8c56ae4d2800261e865f740bea7a6e35749'
    data=json.loads((ROOT/'g030_results.json').read_text())
    count=sum(replay_arm(v) for v in data['archive'].values())
    assert count==data['archived_native_rewrites']
    assert data['primary_objective_met'] is False
    assert data['tap_survey']['counts'].get('both_release_distinct_mutable',0)==0
    return {'verified':True,'package_files':len(manifest['files']),
            'inherited_python_files':len(original['inherited_python_files']),
            'replayed_native_rewrites':count,'causal_histories':len(data['archive']),
            'primary_goal_met':data['primary_objective_met']}

if __name__=='__main__':print(json.dumps(verify(),sort_keys=True))
