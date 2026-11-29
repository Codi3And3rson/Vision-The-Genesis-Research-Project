"""G-029 read-only source, evidence, manifest and archive verifier."""
import hashlib,json
from pathlib import Path
from g029_release import replay_archive

ROOT=Path(__file__).resolve().parent

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def verify():
    inventory=json.loads((ROOT/'G029_FILE_MANIFEST.json').read_text())
    prev=json.loads((ROOT/'SOURCE_INTEGRITY_0_29.json').read_text())
    for x in inventory['files']:
        p=ROOT/x['path']
        assert p.is_file() and p.stat().st_size==x['size'],x['path']
        assert sha(p)==x['sha256'],x['path']
    for x in prev['inherited_python_files']:
        assert sha(ROOT/x['path'])==x['sha256'],x['path']
    assert len(prev['inherited_python_files'])==92
    assert sha(ROOT/'genesis_kernel.py')=='67ae1afcbac32ca8d6422c95c331dfda5bba367cda8d6d4cfd2b85b9cec1ace2'
    assert sha(ROOT/'genesis_explorer.py')=='fb63e7c3ba09278b194533b04f13e8c56ae4d2800261e865f740bea7a6e35749'
    j=json.loads((ROOT/'g029_results.json').read_text())
    count=replay_archive(j['archive'])
    assert count==j['archived_rewrites_verified']
    assert j['survey']['first_branch_independent_releases']==6
    assert j['survey']['full_two_message_handoffs']==0
    return {'verified':True,'manifest_files':len(inventory['files']),
            'inherited_python_files':92,'replayed_native_rewrites':count,
            'first_branch_independent_releases':6,'full_two_message_handoffs':0}

if __name__=='__main__':print(json.dumps(verify(),sort_keys=True))
