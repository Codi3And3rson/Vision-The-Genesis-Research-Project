"""G-037 standalone release integrity and native-rewrite evidence verifier."""
from __future__ import annotations
import argparse
import hashlib
import json
from pathlib import Path
from g037_coupling import ROOT,KERNEL_SHA,verify

def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def check(full=False):
    inherited=json.loads((ROOT/'SOURCE_INTEGRITY_0_36.json').read_text())
    manifest=json.loads((ROOT/'G037_FILE_MANIFEST.json').read_text())
    assert sha(ROOT/'genesis_kernel.py')==KERNEL_SHA
    for name,h in inherited['python_files'].items():
        assert sha(ROOT/name)==h,'Inherited source modified: '+name
    assert len(inherited['python_files'])==117
    assert len(manifest['files'])==manifest['count']
    for name,h in manifest['files'].items():
        assert sha(ROOT/name)==h,'Release checksum mismatch: '+name
    evidence=verify(ROOT/'g037_results.json',full=full)
    return {'founding_kernel_sha256':KERNEL_SHA,
            'inherited_python_preserved':len(inherited['python_files']),
            'release_file_checksums_passed':len(manifest['files']),
            'evidence':evidence}

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--full',action='store_true');args=p.parse_args()
    print(json.dumps(check(args.full),sort_keys=True,indent=2))
