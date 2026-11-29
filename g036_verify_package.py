"""Seed 0.36 release manifest, inherited-source and native history verifier."""
from __future__ import annotations
import argparse
import hashlib
import json
from pathlib import Path
from g036_selector import verify,KERNEL_SHA
ROOT=Path(__file__).resolve().parent

def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def check(full=False):
    inherited=json.loads((ROOT/'SOURCE_INTEGRITY_0_35.json').read_text())
    manifest=json.loads((ROOT/'G036_FILE_MANIFEST.json').read_text())
    assert sha(ROOT/'genesis_kernel.py')==KERNEL_SHA
    assert len(inherited['python_files'])==114
    for name,h in inherited['python_files'].items():
        assert sha(ROOT/name)==h,'Inherited Python source modified: '+name
    assert len(manifest['files'])==manifest['count']
    for name,h in manifest['files'].items():
        assert sha(ROOT/name)==h,'Release checksum mismatch: '+name
    e=verify(ROOT/'g036_results.json',full=full)
    return {'founding_kernel_sha256':KERNEL_SHA,
            'inherited_python_preserved':len(inherited['python_files']),
            'release_file_checksums_passed':len(manifest['files']),
            'independent_evidence_replay':e}

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--full',action='store_true');x=p.parse_args()
    print(json.dumps(check(x.full),indent=2,sort_keys=True))
